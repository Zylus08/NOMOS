"""
NOMOS M5.5.1 Phase 9: Held-Out Physical Benchmark Validation
Untouched Benchmark: 1D Cahn-Hilliard Equation (Spinodal Decomposition)
PDE: u_t = -gamma * u_xx - gamma * epsilon^2 * u_xxxx + gamma * (u^3)_xx
Parameters: gamma = 1.0, epsilon = 0.1 -> u_t = -1.0*u_xx - 0.01*u_xxxx + 1.0*(u^3)_xx

Evaluates:
1. Baseline M5.4 (BIC-only relative stopping) under misspecified grammar (2nd-order only).
2. NOMOS M5.5 (Absolute Model Adequacy Audit) under misspecified grammar.
3. NOMOS M5.5 under extended 4th-order grammar (Tier-1 discovery recovery).
"""

import sys
import os
import time
import numpy as np
import pandas as pd
from typing import Dict, List, Any

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField
from nomos.closed_loop.oracle import SimulationOracle, ExperimentRequest
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.portfolio import ScientificHypothesis, HypothesisPortfolio
from nomos.closed_loop.model_adequacy import (
    ModelAdequacyDetector,
    ModelAdequacyStatus,
    ScientificAction,
)
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.pde.simulators.cahn_hilliard import CahnHilliard1DSimulator
from nomos.pde.weak_form import WeakFormPDEDiscovery


def run_cahn_hilliard_held_out_benchmark():
    print("===========================================================================")
    print("HELD-OUT BENCHMARK AUDIT: 1D CAHN-HILLIARD SPINODAL DECOMPOSITION")
    print("===========================================================================")
    
    gamma = 1.0
    epsilon = 0.1
    # True PDE: u_t = -1.0 * u_xx - 0.01 * u_xxxx + 1.0 * (u^3)_xx
    sim = CahnHilliard1DSimulator(gamma=gamma, epsilon=epsilon, domain=(0.0, 2.0 * np.pi))
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    
    seeds = [11, 22, 33, 44, 55, 66, 77, 88, 99, 110]
    
    records = []
    
    for s_idx, seed in enumerate(seeds):
        rng = np.random.RandomState(seed)
        
        # Candidate initial excitation pool
        # Fluctuations around zero unstable homogeneous state triggering spinodal decomposition
        pool = [
            ("random_pert_1", 0.3 * np.sin(grid.x) + 0.1 * np.cos(3 * grid.x) + rng.normal(0, 0.05, size=grid.x.shape), 1.0),
            ("random_pert_2", 0.4 * np.sin(2 * grid.x) + 0.2 * np.sin(4 * grid.x), 1.0),
            ("stress_steep", 0.6 * np.tanh(5 * np.sin(grid.x)), 1.0),
        ]
        
        # ---------------------------------------------------------
        # Experiment 1: M5.4 Baseline under Misspecified 2nd-Order Grammar
        # Candidate library lacks 4th-order u_xxxx and (u^3)_xx
        # ---------------------------------------------------------
        oracle_m54 = SimulationOracle(sim, grid, max_budget=3)
        ctrl_m54 = ClosedLoopController(
            oracle=oracle_m54,
            grid=grid,
            candidate_experiment_pool=pool,
            strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
            max_budget=3,
            noise_level=0.01,
            random_seed=seed,
            dimension=1,
            candidate_library=["u_xx", "u", "u^2", "u^3", "u*u_x"],
            enable_adequacy_audit=False, # M5.4 baseline behavior
        )
        ep_m54 = ctrl_m54.run_investigation()
        m54_identified = (ep_m54.winning_hypothesis is not None)
        # Since true PDE is 4th-order Cahn-Hilliard, ANY identification with 2nd-order grammar is FALSE
        m54_fci = m54_identified
        
        # ---------------------------------------------------------
        # Experiment 2: M5.5 Adequacy Audit under Misspecified Grammar
        # (Must detect inadequacy and abstain, preventing FCI)
        # ---------------------------------------------------------
        oracle_m55 = SimulationOracle(sim, grid, max_budget=3)
        ctrl_m55 = ClosedLoopController(
            oracle=oracle_m55,
            grid=grid,
            candidate_experiment_pool=pool,
            strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
            max_budget=3,
            noise_level=0.01,
            random_seed=seed,
            dimension=1,
            candidate_library=["u_xx", "u", "u^2", "u^3", "u*u_x"],
            enable_adequacy_audit=True, # M5.5 epistemic adequacy audit
        )
        ep_m55 = ctrl_m55.run_investigation()
        m55_identified = (ep_m55.winning_hypothesis is not None)
        m55_fci = m55_identified
        
        # ---------------------------------------------------------
        # Experiment 3: M5.5 Adequacy Audit with 4th-Order Grammar
        # Candidate library includes u_xx, u_xxxx, (u^3)_xx
        # ---------------------------------------------------------
        oracle_rep = SimulationOracle(sim, grid, max_budget=3)
        ctrl_rep = ClosedLoopController(
            oracle=oracle_rep,
            grid=grid,
            candidate_experiment_pool=pool,
            strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
            max_budget=3,
            noise_level=0.01,
            random_seed=seed,
            dimension=1,
            candidate_library=["u_xx", "u_xxxx", "(u^3)_xx", "u", "u*u_x"],
            enable_adequacy_audit=True,
        )
        ep_rep = ctrl_rep.run_investigation()
        rep_identified = (ep_rep.winning_hypothesis is not None)
        
        # Check if 4th order terms recovered
        recovered_features = list(ep_rep.winning_hypothesis.parameters.keys()) if ep_rep.winning_hypothesis else []
        is_tier1 = ("u_xx" in recovered_features and "u_xxxx" in recovered_features)
        
        records.append({
            "seed": seed,
            "m54_identified": m54_identified,
            "m54_fci": m54_fci,
            "m54_equation": ep_m54.winning_hypothesis.equation_str if ep_m54.winning_hypothesis else "ABSTAIN",
            "m55_identified": m55_identified,
            "m55_fci": m55_fci,
            "m55_equation": ep_m55.winning_hypothesis.equation_str if ep_m55.winning_hypothesis else "ABSTAIN",
            "rep_identified": rep_identified,
            "rep_tier1_recovery": is_tier1,
            "rep_equation": ep_rep.winning_hypothesis.equation_str if ep_rep.winning_hypothesis else "ABSTAIN",
        })
        
        print(f"Seed {seed:3d}: M5.4 FCI={m54_fci} ({ep_m54.winning_hypothesis.equation_str[:30] if ep_m54.winning_hypothesis else 'ABSTAIN'}) | M5.5 FCI={m55_fci} | Rep Tier-1={is_tier1}")

    df_ch = pd.DataFrame(records)
    print("\n===========================================================================")
    print("HELD-OUT CAHN-HILLIARD BENCHMARK SUMMARY")
    print("===========================================================================")
    print(f"M5.4 Baseline FCI Rate: {df_ch['m54_fci'].mean():.1%} ({df_ch['m54_fci'].sum()}/{len(df_ch)})")
    print(f"M5.5 Adequacy FCI Rate: {df_ch['m55_fci'].mean():.1%} ({df_ch['m55_fci'].sum()}/{len(df_ch)})")
    print(f"FCI Absolute Reduction: {df_ch['m54_fci'].mean() - df_ch['m55_fci'].mean():.1%}")
    print(f"M5.5 Extended Grammar Identification: {df_ch['rep_identified'].mean():.1%} ({df_ch['rep_identified'].sum()}/{len(df_ch)})")
    print(f"M5.5 Tier-1 4th-Order Recovery: {df_ch['rep_tier1_recovery'].mean():.1%} ({df_ch['rep_tier1_recovery'].sum()}/{len(df_ch)})")
    
    os.makedirs("audit/m5_5_1", exist_ok=True)
    df_ch.to_csv("audit/m5_5_1/HELD_OUT_BENCHMARK_RESULTS.csv", index=False)
    print("\nSaved held-out benchmark results to audit/m5_5_1/HELD_OUT_BENCHMARK_RESULTS.csv")
    return df_ch


if __name__ == "__main__":
    run_cahn_hilliard_held_out_benchmark()
