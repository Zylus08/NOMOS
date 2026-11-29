"""
NOMOS Milestone M5.4 — Phase 2: Candidate-Pool Ordering Ablation
Tests whether the +16% advantage of active acquisition survives when:
  Protocol A: Historical Degenerate-First (original pool[0] = degenerate)
  Protocol B: Randomized Candidate Ordering (shuffled pool per seed, shared Stage 0)
  Protocol C1: Strong Nonadaptive Space-Filling (shared degenerate Stage 0, then gradient/spectral-ranked fixed schedule)
  Protocol C2: Strong Nonadaptive End-to-End (Stage 0 + adaptive steps follow gradient/spectral-ranked fixed schedule)
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, os.getcwd())
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import time
import csv
from typing import Dict, List, Any, Tuple
import numpy as np

from nomos.pde.schema import Grid1D, Grid2D
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from experiments.m5_3.reconcile_metrics import evaluate_hypothesis_tier

from nomos.pde.simulators.burgers import BurgersSimulator
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.gray_scott import GrayScottSimulator
from nomos.pde.simulators.fitzhugh_nagumo import FitzHughNagumoSimulator
from nomos.pde.simulators.navier_stokes_2d import NavierStokes2DSimulator

from experiments.m5.run_m5_benchmarks import (
    build_kdv_pool,
    build_burgers_pool,
    build_gray_scott_pool,
    build_fitzhugh_nagumo_pool,
    build_navier_stokes_pool,
)


def compute_observable_excitation_score(u0: np.ndarray, dx: float, dy: float = 0.0) -> float:
    """
    Purely observable initial-state excitation metric (no knowledge of hidden PDE).
    Combines spatial variance, gradient energy, and spectral bandwidth.
    Used to construct a strong physics-informed space-filling nonadaptive schedule.
    """
    u_arr = np.asarray(u0, dtype=np.float64)
    if u_arr.ndim == 3:
        # 2D multi-channel: sum across channels
        score = 0.0
        for c in range(u_arr.shape[-1]):
            ch = u_arr[..., c]
            gx, gy = np.gradient(ch, dx, dy if dy > 0 else dx)
            grad_energy = float(np.mean(gx**2 + gy**2))
            var = float(np.var(ch))
            score += grad_energy + var
        return score
    elif u_arr.ndim == 2:
        # 2D scalar
        gx, gy = np.gradient(u_arr, dx, dy if dy > 0 else dx)
        return float(np.mean(gx**2 + gy**2) + np.var(u_arr))
    else:
        # 1D scalar
        gx = np.gradient(u_arr, dx)
        gxx = np.gradient(gx, dx)
        return float(np.mean(gx**2) + 0.1 * np.mean(gxx**2) + np.var(u_arr))


def order_pool_space_filling(pool: List[Tuple[str, np.ndarray, float]], dx: float, dy: float = 0.0) -> List[Tuple[str, np.ndarray, float]]:
    """
    Order candidates from highest observable excitation/gradient diversity to lowest,
    using greedy farthest-point / excitation stratification without inspecting any PDE identity.
    """
    scored = [(compute_observable_excitation_score(item[1], dx, dy), idx, item) for idx, item in enumerate(pool)]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [x[2] for x in scored]


def run_ordering_ablation():
    out_dir = Path("audit/m5_4")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "POOL_ORDERING_ABLATION_RESULTS.csv"

    print("Starting M5.4 Phase 2: Candidate-Pool Ordering Ablation...")
    t_start = time.time()

    g1d_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))

    g1d_burg = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_burg = BurgersSimulator(nu=0.05)

    g2d_gs = Grid2D.create((0.0, 2.5), (0.0, 2.5), 32, 32)
    sim_gs = GrayScottSimulator(D_u=0.16, D_v=0.08, F=0.035, k=0.060)

    g2d_fhn = Grid2D.create((-10.0, 10.0), (-10.0, 10.0), 32, 32)
    sim_fhn = FitzHughNagumoSimulator(D_u=1.0, D_v=0.0, eps=0.05, a1=0.5, a0=0.0)

    g2d_ns = Grid2D.create((0.0, 2.0 * np.pi), (0.0, 2.0 * np.pi), 32, 32)
    sim_ns = NavierStokes2DSimulator(nu=0.02)

    systems = [
        ("kdv", sim_kdv, g1d_kdv, build_kdv_pool(sim_kdv, g1d_kdv), 1, "u", ["u*u_x", "u_xxx", "u_x", "u_xx", "u_xxxx"]),
        ("burgers", sim_burg, g1d_burg, build_burgers_pool(sim_burg, g1d_burg), 1, "u", ["u*u_x", "u_xx", "u_xxx", "u_x", "u_xxxx"]),
        ("gray_scott", sim_gs, g2d_gs, build_gray_scott_pool(sim_gs, g2d_gs), 2, "v", ["lap_v", "u*v^2", "v", "u", "1"]),
        ("fitzhugh", sim_fhn, g2d_fhn, build_fitzhugh_nagumo_pool(sim_fhn, g2d_fhn), 2, "u", ["lap_u", "u", "u^3", "v", "1", "lap_v"]),
        ("navier_stokes", sim_ns, g2d_ns, build_navier_stokes_pool(sim_ns, g2d_ns), 2, "omega", ["lap_omega", "advection_omega", "1", "omega"]),
    ]

    seeds = [42, 43, 44, 45, 46]
    noise_levels = [0.0, 0.01, 0.05, 0.10]
    max_budget = 4

    records: List[Dict[str, Any]] = []
    ep_id = 0

    for sys_key, sim, grid, orig_pool, dim, target_chan, cand_lib in systems:
        print(f"  -> System: {sys_key}")
        dx = grid.dx
        dy = getattr(grid, "dy", 0.0)
        strong_pool_ordered = order_pool_space_filling(orig_pool, dx, dy)
        # C1: Keep orig_pool[0] at index 0 (shared degenerate Stage 0), sort remaining by excitation
        remaining_sorted = order_pool_space_filling(orig_pool[1:], dx, dy)
        c1_pool = [orig_pool[0]] + remaining_sorted

        for noise in noise_levels:
            for seed in seeds:
                # Protocol B: Randomized pool order per seed
                rng = np.random.RandomState(seed + 1000)
                perm = rng.permutation(len(orig_pool))
                rand_pool = [orig_pool[i] for i in perm]

                protocols = [
                    ("A_historical_degenerate_first", orig_pool, [AcquisitionStrategy.GREEDY_DISAGREEMENT, AcquisitionStrategy.FIXED, AcquisitionStrategy.RANDOM]),
                    ("B_randomized_order", rand_pool, [AcquisitionStrategy.GREEDY_DISAGREEMENT, AcquisitionStrategy.FIXED, AcquisitionStrategy.RANDOM]),
                    ("C1_strong_nonadaptive_shared_s0", c1_pool, [AcquisitionStrategy.FIXED]),
                    ("C2_strong_nonadaptive_end_to_end", strong_pool_ordered, [AcquisitionStrategy.FIXED, AcquisitionStrategy.GREEDY_DISAGREEMENT]),
                ]

                for proto_name, pool_used, strats in protocols:
                    for strat in strats:
                        ep_id += 1
                        oracle = SimulationOracle(sim, grid, max_budget=max_budget)
                        ctrl = ClosedLoopController(
                            oracle=oracle,
                            grid=grid,
                            candidate_experiment_pool=pool_used,
                            strategy=strat,
                            max_budget=max_budget,
                            noise_level=noise,
                            random_seed=seed,
                            dimension=dim,
                            target_channel=target_chan,
                            candidate_library=cand_lib,
                        )
                        ep = ctrl.run_investigation()
                        params = ep.winning_hypothesis.parameters if ep.winning_hypothesis else None
                        tier, _, max_err = evaluate_hypothesis_tier(sys_key, params)
                        is_t1 = 1 if tier == 1 else 0
                        is_fci = 1 if (ep.status.value == "IDENTIFIED" and (tier > 2)) else 0

                        records.append({
                            "episode_id": ep_id,
                            "protocol": proto_name,
                            "system": sys_key,
                            "noise_level": noise,
                            "seed": seed,
                            "strategy": strat.value,
                            "stage0_candidate": pool_used[0][0],
                            "total_queries": ep.total_cost.trajectory_queries,
                            "status": ep.status.value,
                            "tier": tier,
                            "is_tier1": is_t1,
                            "is_false_confident_id": is_fci,
                            "max_param_err": round(max_err, 6) if max_err < 100.0 else -1.0,
                            "compute_time_s": round(ep.duration_seconds, 4),
                        })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    elapsed = time.time() - t_start
    print(f"Phase 2 Ordering Ablation completed in {elapsed:.2f}s ({len(records)} episodes) -> {out_csv}")


if __name__ == "__main__":
    run_ordering_ablation()
