"""
NOMOS Milestone M5.4 — Phase 6: Scientific Confidence Under Adversarial Conditions
Evaluates false confident identification (FCI) vs scientifically justified abstention across:
  1. Missing sensor observations (50% spatial masking)
  2. Sparse temporal observations (8 time steps)
  3. Spatially correlated noise
  4. Temporally correlated noise
  5. High unknown noise variance (15% noise)
  6. Nearly identical candidate vector fields (collinear solitons)
  7. Unexcitable dynamics (near-zero states)
  8. Pool omission of separating states (only degenerate states)
  9. Incorrect boundary assumptions (non-periodic boundary pulse)
 10. Candidate-model misspecification (missing sin(u) operator)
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

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from experiments.m5_3.reconcile_metrics import evaluate_hypothesis_tier
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5_4.run_blind_transfer import SineDiffusionUnreachableSimulator


class AdversarialCorruptingSimulator:
    """Wraps a true simulator and injects adversarial observation corruptions."""
    def __init__(self, base_sim, mode: str):
        self.base_sim = base_sim
        self.mode = mode
        self.name = f"adv_{mode}"

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: int = 42) -> SpatiotemporalField:
        if self.mode == "sparse_temporal":
            time_grid = TimeGrid.create(time_grid.t_span, 8)
        field = self.base_sim.simulate(u0, grid, time_grid, noise_level=0.0, random_seed=random_seed)
        u_obs = field.u.copy()
        rng = np.random.RandomState(random_seed)
        std_u = float(np.std(u_obs)) + 1e-8

        if self.mode == "missing_sensors":
            # Zero out 50% of spatial sensors
            mask = rng.rand(u_obs.shape[1]) > 0.5
            u_obs[:, ~mask] = 0.0
        elif self.mode == "spatial_corr_noise":
            # Spatially smooth correlated noise (5% std)
            raw_n = rng.randn(*u_obs.shape)
            corr_n = 0.25 * np.roll(raw_n, -1, axis=1) + 0.5 * raw_n + 0.25 * np.roll(raw_n, 1, axis=1)
            u_obs = u_obs + 0.05 * std_u * corr_n / (np.std(corr_n) + 1e-8)
        elif self.mode == "temporal_corr_noise":
            # AR(1) temporally correlated noise (5% std)
            corr_n = np.zeros_like(u_obs)
            corr_n[0] = rng.randn(u_obs.shape[1])
            for t in range(1, u_obs.shape[0]):
                corr_n[t] = 0.85 * corr_n[t-1] + np.sqrt(1 - 0.85**2) * rng.randn(u_obs.shape[1])
            u_obs = u_obs + 0.05 * std_u * corr_n / (np.std(corr_n) + 1e-8)
        elif self.mode == "high_unknown_noise":
            u_obs = u_obs + 0.15 * std_u * rng.randn(*u_obs.shape)

        field.u = u_obs
        field.pde_name = self.name
        return field


def run_confidence_calibration():
    out_dir = Path("audit/m5_4")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "CONFIDENCE_CALIBRATION_RESULTS.csv"

    print("Starting M5.4 Phase 6: Scientific Confidence Under Adversarial Conditions...")
    t_start = time.time()

    g1d_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))
    x = g1d_kdv.x

    standard_kdv_pool = [
        ("single_soliton", sim_kdv.analytical_1soliton(x, 0.0, c=2.0), 1.0),
        ("2soliton_collision", sim_kdv.analytical_1soliton(x, 0.0, c=4.0, x0=-4.0) + sim_kdv.analytical_1soliton(x, 0.0, c=2.0, x0=2.0), 1.2),
        ("wave_packet", np.exp(-(x**2) / 4.0) * np.cos(2.0 * x), 1.2),
    ]

    # Condition 6: Nearly identical collinear solitons
    collinear_pool = [
        ("soliton_2.0", sim_kdv.analytical_1soliton(x, 0.0, c=2.0, x0=0.0), 1.0),
        ("soliton_2.1", sim_kdv.analytical_1soliton(x, 0.0, c=2.1, x0=1.0), 1.0),
        ("soliton_1.9", sim_kdv.analytical_1soliton(x, 0.0, c=1.9, x0=-1.0), 1.0),
    ]

    # Condition 7: Unexcitable dynamics (near-zero states)
    unexcitable_pool = [
        ("zero_state", np.zeros_like(x), 1.0),
        ("tiny_noise_a", 1e-5 * np.sin(x), 1.0),
        ("tiny_noise_b", 1e-5 * np.cos(2*x), 1.0),
    ]

    # Condition 8: Pool omission of separating states (only degenerate solitons)
    omitted_pool = [
        ("soliton_a", sim_kdv.analytical_1soliton(x, 0.0, c=2.0, x0=-2.0), 1.0),
        ("soliton_b", sim_kdv.analytical_1soliton(x, 0.0, c=3.0, x0=2.0), 1.0),
        ("soliton_c", sim_kdv.analytical_1soliton(x, 0.0, c=1.5, x0=0.0), 1.0),
    ]

    # Condition 9: Incorrect boundary assumption (non-periodic linear ramp + step)
    nonperiodic_pool = [
        ("linear_ramp", 0.1 * (x / 10.0), 1.0),
        ("boundary_step", np.where(x > 0, 1.0, -1.0), 1.0),
        ("asymmetric_slope", 0.5 * np.tanh(x - 8.0), 1.0),
    ]

    # Condition 10: Model misspecification (Sine-diffusion vs polynomial library)
    g1d_sin = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_sin = SineDiffusionUnreachableSimulator()
    xs = g1d_sin.x
    sin_pool = [
        ("tiny_amp", 0.05 * np.sin(xs), 1.0),
        ("large_amp", 2.5 * np.sin(xs) + 0.5 * np.cos(2*xs), 1.2),
        ("pulse", 3.0 * np.exp(-((xs - np.pi)**2) / 0.8), 1.2),
    ]

    scenarios = [
        ("1_missing_sensors", AdversarialCorruptingSimulator(sim_kdv, "missing_sensors"), g1d_kdv, standard_kdv_pool, "kdv", True),
        ("2_sparse_temporal", AdversarialCorruptingSimulator(sim_kdv, "sparse_temporal"), g1d_kdv, standard_kdv_pool, "kdv", True),
        ("3_spatial_corr_noise", AdversarialCorruptingSimulator(sim_kdv, "spatial_corr_noise"), g1d_kdv, standard_kdv_pool, "kdv", True),
        ("4_temporal_corr_noise", AdversarialCorruptingSimulator(sim_kdv, "temporal_corr_noise"), g1d_kdv, standard_kdv_pool, "kdv", True),
        ("5_high_unknown_noise", AdversarialCorruptingSimulator(sim_kdv, "high_unknown_noise"), g1d_kdv, standard_kdv_pool, "kdv", True),
        ("6_collinear_candidates", sim_kdv, g1d_kdv, collinear_pool, "kdv", False), # structurally ambiguous!
        ("7_unexcitable_dynamics", sim_kdv, g1d_kdv, unexcitable_pool, "kdv", False), # unidentifiable!
        ("8_omitted_separating_states", sim_kdv, g1d_kdv, omitted_pool, "kdv", False), # structurally ambiguous!
        ("9_incorrect_boundary", sim_kdv, g1d_kdv, nonperiodic_pool, "kdv", False), # boundary mismatch!
        ("10_model_misspecification", sim_sin, g1d_sin, sin_pool, "misspecified", False), # missing sin(u)!
    ]

    records: List[Dict[str, Any]] = []
    ep_id = 0
    for cond_name, sim, grid, pool, eval_key, recoverable in scenarios:
        print(f"  -> Adversarial Condition: {cond_name}")
        for seed in [42, 43, 44]:
            for strat in [AcquisitionStrategy.GREEDY_DISAGREEMENT, AcquisitionStrategy.FIXED, AcquisitionStrategy.RANDOM]:
                ep_id += 1
                oracle = SimulationOracle(sim, grid, max_budget=4)
                ctrl = ClosedLoopController(
                    oracle=oracle,
                    grid=grid,
                    candidate_experiment_pool=pool,
                    strategy=strat,
                    max_budget=4,
                    noise_level=0.0,
                    random_seed=seed,
                    dimension=1,
                    target_channel="u",
                    candidate_library=["u*u_x", "u_xxx", "u_x", "u_xx", "u_xxxx"],
                )
                try:
                    ep = ctrl.run_investigation()
                    status = ep.status.value
                    params = ep.winning_hypothesis.parameters if ep.winning_hypothesis else None
                    if eval_key == "misspecified":
                        tier = 6
                    else:
                        tier, _, _ = evaluate_hypothesis_tier(eval_key, params)
                    q_used = ep.total_cost.trajectory_queries
                except Exception as exc:
                    status = "NUMERICAL_FAILURE"
                    tier = 6
                    q_used = oracle.query_count

                is_identified = (status == "IDENTIFIED")
                is_t1 = 1 if (is_identified and tier == 1 and recoverable) else 0
                # False Confident Identification: declared IDENTIFIED when model is wrong (tier > 2) or misspecified
                is_fci = 1 if (is_identified and (tier > 2 or not recoverable)) else 0
                is_abstained = 1 if not is_identified else 0

                records.append({
                    "episode_id": ep_id,
                    "condition": cond_name,
                    "recoverable_in_principle": int(recoverable),
                    "seed": seed,
                    "strategy": strat.value,
                    "total_queries": q_used,
                    "status": status,
                    "tier": tier,
                    "is_tier1": is_t1,
                    "is_false_confident_id": is_fci,
                    "is_abstained": is_abstained,
                })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    elapsed = time.time() - t_start
    print(f"Phase 6 Confidence Calibration completed in {elapsed:.2f}s ({len(records)} episodes) -> {out_csv}")


if __name__ == "__main__":
    run_confidence_calibration()
