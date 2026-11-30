"""
NOMOS M5.6.2 Phase 0: Minimal Executable Reproductions of the 4 Established Defects
Executed BEFORE any implementation repairs.
"""

import sys
import os
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.model_adequacy import ModelAdequacyDetector, ScientificAction
from nomos.closed_loop.portfolio import HypothesisPortfolio, ScientificHypothesis
from nomos.pde.weak_form import WeakFormPDEDiscovery
from experiments.m5_5.run_grammar_incompleteness import (
    ExponentialActivationSimulator,
    RationalKineticsSimulator,
)
from experiments.m5_6.run_adequacy_ablations_and_matched_coverage import PorousMediumSimulator


def reproduce_defect_1_and_2_expo_303():
    print("--- REPRODUCING DEFECT 1A & 2: m561_expo_303 (Bypass + In-Sample Post-Expansion) ---")
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim = ExponentialActivationSimulator(domain=(0.0, 2.0 * np.pi))
    pool = [
        ("mild_comb", 0.4 * np.sin(grid.x), 1.0),
        ("mod_comb", 1.0 * np.cos(2.0 * grid.x), 1.0),
        ("hot_spot", 2.2 * np.sin(grid.x) + 0.5 * np.cos(3.0 * grid.x), 1.0),
        ("intense_comb", 2.5 * np.cos(grid.x) - 0.7 * np.sin(2.0 * grid.x), 1.0),
    ]
    oracle = SimulationOracle(sim, grid, max_budget=4)
    ctrl = ClosedLoopController(
        oracle=oracle,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        max_budget=4,
        noise_level=0.01,
        random_seed=303,
        dimension=1,
        candidate_library=["u_xx", "u", "u^2", "u^3", "u*u_x"],
        enable_adequacy_audit=True,
    )
    ep = ctrl.run_investigation()
    print(f"  Status: {ep.status.value} | Queries: {oracle.query_count}")
    print(f"  Winning Eq: {ep.winning_hypothesis.equation_str if ep.winning_hypothesis else 'NONE'}")
    print(f"  Origin: {ep.winning_hypothesis.origin if ep.winning_hypothesis else 'NONE'}")
    if ep.trace:
        last = ep.trace[-1].metadata
        diag = last.get("diagnostics", {})
        print(f"  Diagnostics: weak_err={diag.get('weak_form_rel_err')}, nrmse={diag.get('vector_field_nrmse')}, r_s={diag.get('spatial_autocorr')}")


def reproduce_defect_1b_rational_t080():
    print("\n--- REPRODUCING DEFECT 1B: Rational-Kinetics at T=0.80 Bypass ---")
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    tg = TimeGrid.create(t_span=(0.0, 0.80), num_steps=61)
    sim = RationalKineticsSimulator(domain=(0.0, 2.0 * np.pi))
    f_r = sim.simulate(2.0 * np.sin(grid.x) + 2.5, grid, tg, noise_level=0.01, random_seed=42)
    ws = WeakFormPDEDiscovery(num_test_functions=60, threshold=0.04, random_seed=42)
    res_r = ws.fit(f_r, candidate_features=["u_xx", "u", "u^2", "u^3"])
    p_r = HypothesisPortfolio()
    p_r.register(ScientificHypothesis(
        id="h_rat_poly", equation_str=res_r.discovered_equation, features=res_r.feature_names,
        parameters=res_r.coefficients, complexity=len(res_r.coefficients) * 2, origin="poly", val_mse=res_r.residual_norm**2
    ))
    det = ModelAdequacyDetector()
    rep = det.audit_adequacy(p_r, [f_r], budget_used=4, max_budget=4, noise_level=0.01)
    print(f"  Status: {rep.status.value} | Action: {rep.action.value}")
    print(f"  weak_err={rep.diagnostics.get('weak_form_rel_err')}, nrmse={rep.diagnostics.get('vector_field_nrmse')}")


def reproduce_defect_3_zero_confidence():
    print("\n--- REPRODUCING DEFECT 3: Constant-Zero Confidence Scores in M5.6.1 Ledger ---")
    df = pd.read_csv("audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv")
    print(f"  Rows with confidence_score == 0.0: {(df['confidence_score'] == 0.0).sum()} / {len(df)}")
    print(f"  Rows with NaN weak_form_rel_err: {df['weak_form_rel_err'].isna().sum()} / {len(df)}")


def reproduce_defect_4_porous_overflow():
    print("\n--- REPRODUCING DEFECT 4: Porous Medium Explicit Euler Overflow ---")
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    tg = TimeGrid.create(t_span=(0.0, 0.5), num_steps=30)
    sim = PorousMediumSimulator(domain=(0.0, 2.0 * np.pi))
    u0 = 1.8 * np.sin(grid.x) + 2.2
    field = sim.simulate(u0, grid, tg, noise_level=0.01, random_seed=42)
    print(f"  Any NaN: {np.isnan(field.u).any()} | Any Inf: {np.isinf(field.u).any()} | Max |u|: {np.nanmax(np.abs(field.u))}")


if __name__ == "__main__":
    reproduce_defect_1_and_2_expo_303()
    reproduce_defect_1b_rational_t080()
    reproduce_defect_3_zero_confidence()
    reproduce_defect_4_porous_overflow()
