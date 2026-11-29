"""
NOMOS Milestone M5.4 — Phase 4: Strong Active Acquisition Baselines
Compares instantaneous greedy disagreement against strong active policies:
  - Full-portfolio predictive variance (UNCERTAINTY_AWARE)
  - Multi-hypothesis Bayesian B-optimal discrimination (MODEL_DISCRIMINATION)
  - Finite-horizon model rollout disagreement (ROLLOUT_DISAGREEMENT)
  - Short-horizon observation-space disagreement (SHORT_HORIZON_OBSERVATION)
  - Cost-normalized disagreement (COST_NORMALIZED)
  - Physics-informed gradient-ranked nonadaptive (HANDCRAFTED_SCHEDULE)
  - Uniform random (RANDOM) & Randomized-order fixed (FIXED)
Measures both observation efficiency (Tier 1, FCI, queries) and computational efficiency (wall-clock runtime).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, os.getcwd())
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import time
import csv
from typing import Dict, List, Any
import numpy as np

from nomos.pde.schema import Grid1D, Grid2D
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from experiments.m5_3.reconcile_metrics import evaluate_hypothesis_tier

from nomos.pde.simulators.burgers import BurgersSimulator
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.gray_scott import GrayScottSimulator
from nomos.pde.simulators.navier_stokes_2d import NavierStokes2DSimulator

from experiments.m5.run_m5_benchmarks import (
    build_kdv_pool,
    build_burgers_pool,
    build_gray_scott_pool,
    build_navier_stokes_pool,
)


def run_strong_baselines():
    out_dir = Path("audit/m5_4")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "STRONG_ACTIVE_BASELINES_RESULTS.csv"

    print("Starting M5.4 Phase 4: Strong Active Acquisition Baselines...")
    t_start = time.time()

    g1d_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))

    g1d_burg = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_burg = BurgersSimulator(nu=0.05)

    g2d_gs = Grid2D.create((0.0, 2.5), (0.0, 2.5), 32, 32)
    sim_gs = GrayScottSimulator(D_u=0.16, D_v=0.08, F=0.035, k=0.060)

    g2d_ns = Grid2D.create((0.0, 2.0 * np.pi), (0.0, 2.0 * np.pi), 32, 32)
    sim_ns = NavierStokes2DSimulator(nu=0.02)

    systems = [
        ("kdv", sim_kdv, g1d_kdv, build_kdv_pool(sim_kdv, g1d_kdv), 1, "u", ["u*u_x", "u_xxx", "u_x", "u_xx", "u_xxxx"]),
        ("burgers", sim_burg, g1d_burg, build_burgers_pool(sim_burg, g1d_burg), 1, "u", ["u*u_x", "u_xx", "u_xxx", "u_x", "u_xxxx"]),
        ("gray_scott", sim_gs, g2d_gs, build_gray_scott_pool(sim_gs, g2d_gs), 2, "v", ["lap_v", "u*v^2", "v", "u", "1"]),
        ("navier_stokes", sim_ns, g2d_ns, build_navier_stokes_pool(sim_ns, g2d_ns), 2, "omega", ["lap_omega", "advection_omega", "1", "omega"]),
    ]

    strategies = [
        AcquisitionStrategy.GREEDY_DISAGREEMENT,
        AcquisitionStrategy.COST_NORMALIZED,
        AcquisitionStrategy.UNCERTAINTY_AWARE,
        AcquisitionStrategy.MODEL_DISCRIMINATION,
        AcquisitionStrategy.ROLLOUT_DISAGREEMENT,
        AcquisitionStrategy.SHORT_HORIZON_OBSERVATION,
        AcquisitionStrategy.HANDCRAFTED_SCHEDULE,
        AcquisitionStrategy.RANDOM,
        AcquisitionStrategy.FIXED,
    ]

    seeds = [42, 43, 44]
    noise_levels = [0.0, 0.01, 0.05]
    max_budget = 4

    records: List[Dict[str, Any]] = []
    ep_id = 0

    for sys_key, sim, grid, orig_pool, dim, target_chan, cand_lib in systems:
        print(f"  -> System: {sys_key}")
        for noise in noise_levels:
            for seed in seeds:
                # Use randomized pool order to avoid degenerate-first bias
                rng = np.random.RandomState(seed + 2000)
                perm = rng.permutation(len(orig_pool))
                pool = [orig_pool[i] for i in perm]

                for strat in strategies:
                    ep_id += 1
                    t0 = time.perf_counter()
                    oracle = SimulationOracle(sim, grid, max_budget=max_budget)
                    ctrl = ClosedLoopController(
                        oracle=oracle,
                        grid=grid,
                        candidate_experiment_pool=pool,
                        strategy=strat,
                        max_budget=max_budget,
                        noise_level=noise,
                        random_seed=seed,
                        dimension=dim,
                        target_channel=target_chan,
                        candidate_library=cand_lib,
                    )
                    ep = ctrl.run_investigation()
                    wall_s = time.perf_counter() - t0

                    params = ep.winning_hypothesis.parameters if ep.winning_hypothesis else None
                    tier, _, max_err = evaluate_hypothesis_tier(sys_key, params)
                    is_t1 = 1 if tier == 1 else 0
                    is_fci = 1 if (ep.status.value == "IDENTIFIED" and tier > 2) else 0

                    records.append({
                        "episode_id": ep_id,
                        "system": sys_key,
                        "noise_level": noise,
                        "seed": seed,
                        "strategy": strat.value,
                        "total_queries": ep.total_cost.trajectory_queries,
                        "status": ep.status.value,
                        "tier": tier,
                        "is_tier1": is_t1,
                        "is_false_confident_id": is_fci,
                        "wall_clock_s": round(wall_s, 4),
                        "oracle_sim_s": round(ep.total_cost.compute_time_seconds, 4),
                        "learner_acq_s": round(max(0.0, wall_s - ep.total_cost.compute_time_seconds), 4),
                    })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    elapsed = time.time() - t_start
    print(f"Phase 4 Strong Active Baselines completed in {elapsed:.2f}s ({len(records)} episodes) -> {out_csv}")


if __name__ == "__main__":
    run_strong_baselines()
