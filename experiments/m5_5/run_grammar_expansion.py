"""
NOMOS Milestone M5.5 — Phase 8: Grammar Expansion & Recovery Benchmark
Evaluates whether the autonomous controller recovers true physical governing laws
after diagnosing model inadequacy by expanding its hypothesis space.
"""

import os
import sys
import time
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.closed_loop.oracle import SimulationOracle, ExperimentRequest
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.diagnostics import IdentifiabilityStatus
from nomos.closed_loop.model_adequacy import ModelAdequacyStatus, ScientificAction
from experiments.m5_5.run_grammar_incompleteness import (
    SineDiffusionSimulator,
    RationalKineticsSimulator,
)


def run_grammar_expansion_benchmark():
    print("=" * 70)
    print("NOMOS M5.5 Phase 8: Autonomous Grammar Expansion Benchmark")
    print("Testing recovery of Sine-Diffusion and Rational-Kinetics")
    print("=" * 70)

    systems = [
        ("Sine-Diffusion", SineDiffusionSimulator(domain=(-np.pi, np.pi)), (-np.pi, np.pi), "sin(u)"),
        ("Rational-Kinetics", RationalKineticsSimulator(domain=(0.0, 2*np.pi)), (0.0, 2*np.pi), "u/(1+u)"),
    ]

    seeds = [42, 101, 202, 303]
    records = []

    for sys_name, sim, domain, target_term in systems:
        grid = Grid1D.create(domain, 64)
        pool = [
            ("sine_wave", np.sin(grid.x), 0.1),
            ("high_amp_sine", 2.2 * np.sin(grid.x), 0.1),
            ("gaussian", np.exp(-(grid.x - np.mean(grid.x))**2), 0.1),
            ("multi_harmonic", np.sin(grid.x) + 0.5 * np.cos(2 * grid.x), 0.1),
        ]

        for seed in seeds:
            oracle = SimulationOracle(sim, grid)
            # Candidate library initially EXCLUDES the true non-polynomial operator
            ctrl = ClosedLoopController(
                oracle=oracle,
                grid=grid,
                candidate_experiment_pool=pool,
                strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
                max_budget=4,
                noise_level=0.005,
                random_seed=seed,
                dimension=1,
                target_channel="u",
                candidate_library=["u", "u_xx", "u*u_x", "u^2", "u^3"],
                lambda_falsify=0.8,
            )
            ep = ctrl.run_investigation()

            # Did grammar expansion trigger?
            expansion_triggered = any(
                step.metadata.get("action") == ScientificAction.EXPAND_HYPOTHESIS_SPACE.value
                for step in ep.trace
            ) or (target_term in ctrl.candidate_library)

            winning_h = ep.winning_hypothesis
            win_eq = winning_h.equation_str if winning_h else "None"
            target_recovered = (winning_h is not None and target_term in winning_h.parameters)
            is_identified = (ep.status == IdentifiabilityStatus.IDENTIFIED)

            records.append({
                "system": sys_name,
                "seed": seed,
                "target_term": target_term,
                "queries_used": ep.trace[-1].iteration + 1 if ep.trace else 1,
                "final_status": ep.status.value,
                "winning_equation": win_eq,
                "expansion_triggered": expansion_triggered,
                "target_recovered": target_recovered,
                "is_identified": is_identified,
            })
            print(f"[{sys_name:18s}] Seed {seed:3d}: Status={ep.status.value:18s} "
                  f"Expanded={str(expansion_triggered):5s} Recovered={str(target_recovered):5s} Eq={win_eq}")

    df = pd.DataFrame(records)
    out_csv = "audit/m5_5/GRAMMAR_EXPANSION_RESULTS.csv"
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    df.to_csv(out_csv, index=False)
    print(f"\nSaved results to {out_csv}")
    print("\nSummary by System:")
    summary = df.groupby("system")[["expansion_triggered", "target_recovered", "is_identified"]].mean()
    print(summary)


if __name__ == "__main__":
    run_grammar_expansion_benchmark()
