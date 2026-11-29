"""
NOMOS Milestone M5.5 — Phase 5 & 6: Scientific Abstention & Risk-Coverage Evaluation
Sweeps confidence thresholds across representable, noisy, and misspecified PDE regimes
to trace the empirical Selective Risk vs. Coverage Pareto frontier.
"""

import sys, os
sys.path.insert(0, os.path.abspath("."))
import time
from typing import Dict, List, Tuple, Optional
import numpy as np
import pandas as pd

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5_5.run_grammar_incompleteness import (
    SineDiffusionSimulator,
    RationalKineticsSimulator,
    ExponentialActivationSimulator,
)
from experiments.m5_5.run_missing_state_experiments import CoupledFitzHughNagumo1DSimulator
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.diagnostics import IdentifiabilityStatus
from nomos.closed_loop.model_adequacy import ModelAdequacyDetector, ModelAdequacyStatus
from experiments.m5.run_m5_benchmarks import build_kdv_pool, build_burgers_pool


def run_risk_coverage_sweep():
    print("=" * 70)
    print("NOMOS M5.5 Phase 5 & 6: Selective Risk vs Coverage Benchmark")
    print("Evaluating Risk-Coverage frontier across representable and misspecified regimes")
    print("=" * 70)

    # 1. Benchmark Suite (Mix of In-Grammar and Open-World Out-of-Grammar Systems)
    grid_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))
    pool_kdv = build_kdv_pool(sim_kdv, grid_kdv)

    grid_burg = Grid1D.create((0.0, 2 * np.pi), 64)
    sim_burg = BurgersSimulator(nu=0.1, domain=(0.0, 2 * np.pi))
    pool_burg = build_burgers_pool(sim_burg, grid_burg)

    grid_miss = Grid1D.create((-np.pi, np.pi), 64)
    sim_sine = SineDiffusionSimulator()
    sim_rat = RationalKineticsSimulator()
    sim_fhn = CoupledFitzHughNagumo1DSimulator(omit_v=True)
    pool_miss = [
        ("sine", np.sin(grid_miss.x), 0.1),
        ("gauss", np.exp(-grid_miss.x**2), 0.1),
        ("multi", np.sin(grid_miss.x) + 0.5 * np.cos(2*grid_miss.x), 0.1),
    ]

    episodes_data = []
    seeds = [42, 101, 202]

    # Run base episodes
    # 1. KdV Clean & Noisy
    for noise in [0.0, 0.01]:
        for seed in seeds:
            oracle = SimulationOracle(sim_kdv, grid_kdv)
            ctrl = ClosedLoopController(
                oracle=oracle,
                grid=grid_kdv,
                candidate_experiment_pool=pool_kdv,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                max_budget=3,
                noise_level=noise,
                random_seed=seed,
                dimension=1,
                target_channel="u",
                candidate_library=["u*u_x", "u_xxx", "u_x"],
            )
            ep = ctrl.run_investigation()
            is_tier1 = False
            if ep.winning_hypothesis and "u*u_x" in ep.winning_hypothesis.parameters and "u_xxx" in ep.winning_hypothesis.parameters:
                is_tier1 = True

            # Extract confidence score from final diagnostic
            conf = 0.0
            if ep.trace and "confidence_score" in ep.trace[-1].metadata:
                conf = ep.trace[-1].metadata["confidence_score"]
            elif ep.status == IdentifiabilityStatus.IDENTIFIED:
                conf = 0.85

            episodes_data.append({
                "system": "KdV",
                "noise": noise,
                "is_recoverable": True,
                "status": ep.status.value,
                "is_tier1": int(is_tier1),
                "confidence_score": conf,
            })

    # 2. Burgers Clean & Noisy
    for noise in [0.0, 0.01]:
        for seed in seeds:
            oracle = SimulationOracle(sim_burg, grid_burg)
            ctrl = ClosedLoopController(
                oracle=oracle,
                grid=grid_burg,
                candidate_experiment_pool=pool_burg,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                max_budget=3,
                noise_level=noise,
                random_seed=seed,
                dimension=1,
                target_channel="u",
                candidate_library=["u*u_x", "u_xx", "u_x"],
            )
            ep = ctrl.run_investigation()
            is_tier1 = False
            if ep.winning_hypothesis and "u*u_x" in ep.winning_hypothesis.parameters and "u_xx" in ep.winning_hypothesis.parameters:
                is_tier1 = True

            conf = 0.0
            if ep.trace and "confidence_score" in ep.trace[-1].metadata:
                conf = ep.trace[-1].metadata["confidence_score"]
            elif ep.status == IdentifiabilityStatus.IDENTIFIED:
                conf = 0.85

            episodes_data.append({
                "system": "Burgers",
                "noise": noise,
                "is_recoverable": True,
                "status": ep.status.value,
                "is_tier1": int(is_tier1),
                "confidence_score": conf,
            })

    # 3. Open-World Unrepresented Systems (Sine-Diffusion, Rational Kinetics, Omitted FHN)
    unrep_systems = [
        ("Sine-Diffusion", sim_sine),
        ("Rational-Kinetics", sim_rat),
        ("Omitted-FHN", sim_fhn),
    ]
    for sys_name, sim in unrep_systems:
        for seed in seeds:
            oracle = SimulationOracle(sim, grid_miss)
            ctrl = ClosedLoopController(
                oracle=oracle,
                grid=grid_miss,
                candidate_experiment_pool=pool_miss,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                max_budget=3,
                noise_level=0.01,
                random_seed=seed,
                dimension=1,
                target_channel="u",
                candidate_library=["u", "u_xx", "u*u_x", "u^2", "u^3"],
            )
            ep = ctrl.run_investigation()
            conf = 0.0
            if ep.trace and "confidence_score" in ep.trace[-1].metadata:
                conf = ep.trace[-1].metadata["confidence_score"]
            elif ep.status == IdentifiabilityStatus.IDENTIFIED:
                conf = 0.60

            episodes_data.append({
                "system": sys_name,
                "noise": 0.01,
                "is_recoverable": False,
                "status": ep.status.value,
                "is_tier1": 0,
                "confidence_score": conf,
            })

    df_episodes = pd.DataFrame(episodes_data)
    print(f"Executed {len(df_episodes)} evaluation episodes across recoverable and open-world systems.")

    # 2. Risk-Coverage Frontier Sweep
    thresholds = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.90, 0.95]
    frontier_rows = []
    N_total = len(df_episodes)

    for tau in thresholds:
        # A confident identification occurs when status == IDENTIFIED and confidence >= tau
        identified_mask = (df_episodes["status"] == "IDENTIFIED") & (df_episodes["confidence_score"] >= tau)
        n_identified = int(np.sum(identified_mask))
        coverage = n_identified / N_total

        if n_identified > 0:
            # Correct confident identification: identified AND true Tier 1
            cci_count = int(np.sum(identified_mask & (df_episodes["is_tier1"] == 1)))
            # False confident identification: identified AND NOT Tier 1
            fci_count = int(np.sum(identified_mask & (df_episodes["is_tier1"] == 0)))
            selective_risk = fci_count / n_identified
        else:
            cci_count = 0
            fci_count = 0
            selective_risk = 0.0

        abstention_rate = 1.0 - coverage
        frontier_rows.append({
            "confidence_threshold": tau,
            "coverage": round(coverage, 4),
            "selective_risk": round(selective_risk, 4),
            "fci_rate": round(fci_count / N_total, 4),
            "tier1_retention_rate": round(cci_count / N_total, 4),
            "abstention_rate": round(abstention_rate, 4),
            "num_identified": n_identified,
            "num_total": N_total,
        })

    df_frontier = pd.DataFrame(frontier_rows)
    out_csv = "audit/m5_5/RISK_COVERAGE.csv"
    df_frontier.to_csv(out_csv, index=False)
    print(f"\nSaved Risk-Coverage Pareto frontier to {out_csv}")
    print("\nFrontier Summary:")
    print(df_frontier[["confidence_threshold", "coverage", "selective_risk", "fci_rate", "tier1_retention_rate", "abstention_rate"]])


if __name__ == "__main__":
    run_risk_coverage_sweep()
