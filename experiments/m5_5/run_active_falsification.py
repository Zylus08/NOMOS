"""
NOMOS Milestone M5.5 — Phase 7: Active Model Criticism Benchmark
Evaluates whether AcquisitionStrategy.ACTIVE_MODEL_CRITICISM actively selects
adversarial, high-stress experimental conditions that expose model inadequacy,
compared against passive/greedy disagreement.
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
from experiments.m5_5.run_grammar_incompleteness import SineDiffusionSimulator


def run_active_criticism_benchmark():
    print("=" * 70)
    print("NOMOS M5.5 Phase 7: Active Model Criticism Experimentation")
    print("Comparing ACTIVE_MODEL_CRITICISM vs GREEDY_DISAGREEMENT on Sine-Diffusion")
    print("=" * 70)

    sim = SineDiffusionSimulator(domain=(-np.pi, np.pi))
    grid = Grid1D.create((-np.pi, np.pi), 64)

    # Candidate pool includes both gentle (low amplitude) and stressful (high amplitude/curvature) states
    pool = [
        ("gentle_sine", 0.5 * np.sin(grid.x), 0.1),
        ("medium_gaussian", np.exp(-(grid.x)**2), 0.1),
        ("gentle_cosine", 0.6 * np.cos(grid.x), 0.1),
        ("adversarial_high_amp_sine", 2.8 * np.sin(grid.x), 0.1),
        ("adversarial_steep_wave", 2.5 * np.sin(2 * grid.x), 0.1),
    ]

    strategies = [
        AcquisitionStrategy.GREEDY_DISAGREEMENT,
        AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
    ]
    seeds = [42, 101, 202, 303, 404]

    records = []

    for strat in strategies:
        for seed in seeds:
            oracle = SimulationOracle(sim, grid)
            # Candidate library initially restricted to standard polynomial basis (missing sin(u))
            ctrl = ClosedLoopController(
                oracle=oracle,
                grid=grid,
                candidate_experiment_pool=pool,
                strategy=strat,
                max_budget=4,
                noise_level=0.01,
                random_seed=seed,
                dimension=1,
                target_channel="u",
                candidate_library=["u", "u_xx", "u*u_x", "u^2", "u^3"],
                lambda_falsify=0.8,
            )
            ep = ctrl.run_investigation()

            # Analyze traces
            selected_exps = [step.selected_experiment for step in ep.trace]
            adversarial_picked = any("adversarial" in exp for exp in selected_exps)
            
            # Did it trigger EXPAND_HYPOTHESIS_SPACE?
            triggered_expansion = any(
                step.metadata.get("action") == ScientificAction.EXPAND_HYPOTHESIS_SPACE.value
                for step in ep.trace
            )

            # Max weak-form error encountered during investigation
            max_weak_err = max(
                (step.metadata.get("weak_form_rel_err", 0.0) for step in ep.trace),
                default=0.0
            )

            is_fci = (ep.status == IdentifiabilityStatus.IDENTIFIED and (ep.winning_hypothesis is not None and "sin(u)" not in ep.winning_hypothesis.parameters))
            is_recovered = (ep.status == IdentifiabilityStatus.IDENTIFIED and (ep.winning_hypothesis is not None and "sin(u)" in ep.winning_hypothesis.parameters))
            is_abstained = (ep.status in (IdentifiabilityStatus.NONIDENTIFIABLE, IdentifiabilityStatus.BUDGET_EXHAUSTED))

            win_eq = ep.winning_hypothesis.equation_str if ep.winning_hypothesis else "None"

            records.append({
                "strategy": strat.value,
                "seed": seed,
                "queries_used": ep.trace[-1].iteration + 1 if ep.trace else 1,
                "final_status": ep.status.value,
                "winning_equation": win_eq,
                "adversarial_picked": adversarial_picked,
                "triggered_expansion": triggered_expansion,
                "is_recovered": is_recovered,
                "is_fci": is_fci,
                "is_abstained": is_abstained,
                "max_weak_err": round(max_weak_err, 4),
                "selected_sequence": " -> ".join(selected_exps),
            })
            print(f"[{strat.value.upper():22s}] Seed {seed:3d}: Status={ep.status.value:18s} "
                  f"AdvPicked={str(adversarial_picked):5s} Recovered={str(is_recovered):5s} Eq={win_eq}")

    df = pd.DataFrame(records)
    out_csv = "audit/m5_5/ACTIVE_MODEL_CRITICISM_RESULTS.csv"
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    df.to_csv(out_csv, index=False)
    print(f"\nSaved benchmark results to {out_csv}")
    print("\nSummary by Strategy:")
    summary = df.groupby("strategy")[["adversarial_picked", "triggered_expansion", "is_recovered", "is_fci", "is_abstained"]].mean()
    print(summary)


if __name__ == "__main__":
    run_active_criticism_benchmark()
