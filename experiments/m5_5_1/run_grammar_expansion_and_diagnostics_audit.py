"""
NOMOS M5.5.1 Phase 5 & 6: Grammar Expansion Autonomy & Misspecification Diagnostics Audit
Audits:
1. Autonomy and bounds of grammar expansion (Tier-2 basis vs unbounded symbolic grammar).
   - Test Sine-Diffusion (operator IN expansion set: sin(u))
   - Test ExponentialActivation (operator OUTSIDE expansion set: exp(-u))
2. Diagnostic separation and confusion matrix across:
   - Representable physics (Burgers)
   - Missing latent state (FitzHugh-Nagumo)
   - Omitted nonlinear operator (Rational-Kinetics under polynomial grammar)
   - Unexcited data (Zero-amplitude field)
"""

import sys
import os
import time
import numpy as np
import pandas as pd
from typing import Dict, List, Any

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField
from nomos.closed_loop.model_adequacy import (
    ModelAdequacyDetector,
    ModelAdequacyStatus,
    ScientificAction,
)
from nomos.closed_loop.portfolio import (
    ScientificHypothesis,
    HypothesisPortfolio,
    HypothesisStatus,
)
from nomos.closed_loop.oracle import SimulationOracle, ExperimentRequest
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5_5.run_grammar_incompleteness import (
    SineDiffusionSimulator,
    RationalKineticsSimulator,
    ExponentialActivationSimulator,
)
from experiments.m5_5.run_missing_state_experiments import CoupledFitzHughNagumo1DSimulator
from nomos.pde.weak_form import WeakFormPDEDiscovery


def run_grammar_expansion_boundary_test():
    print("===========================================================================")
    print("AUDIT: GRAMMAR EXPANSION BOUNDARY & SAFE FAILURE UNDER UNKNOWN OPERATORS")
    print("===========================================================================")
    
    grid = Grid1D.create((-np.pi, np.pi), 64)
    tg = TimeGrid.create(t_span=(0.0, 0.2), num_steps=31)
    
    # 1. Sine-Diffusion (operator IN expansion list)
    sim_sine = SineDiffusionSimulator(domain=(-np.pi, np.pi))
    oracle_sine = SimulationOracle(sim_sine, grid, max_budget=4)
    pool_sine = [("sine_init", 2.5 * np.sin(grid.x), 1.0)]
    
    ctrl_sine = ClosedLoopController(
        oracle=oracle_sine,
        grid=grid,
        candidate_experiment_pool=pool_sine,
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        max_budget=4,
        noise_level=0.0,
        random_seed=42,
        dimension=1,
        enable_adequacy_audit=True,
    )
    
    # Observe first field
    req = ExperimentRequest(experiment_id="exp_0", u0=pool_sine[0][1], t_span=(0.0, 0.2), num_time_steps=31)
    resp_sine = oracle_sine.execute_experiment(req)
    
    added_sine = ctrl_sine._expand_grammar_and_rehypothesize(resp_sine.field, iteration=1)
    
    sine_recovered = False
    best_sine_hyp = None
    for hyp in ctrl_sine.portfolio.get_all():
        if "sin(u)" in hyp.features:
            sine_recovered = True
            best_sine_hyp = hyp
            break
            
    print(f"  [Operator IN Expansion Set (sin(u))]")
    print(f"    Operators Added to Library: {added_sine}")
    print(f"    Recovered Equation: {best_sine_hyp.equation_str if best_sine_hyp else 'None'}")
    print(f"    Weak-Form Residual: {best_sine_hyp.train_mse**0.5:.6f}" if best_sine_hyp else "")
    
    # 2. Exponential Activation (operator exp(-u) OUTSIDE expansion set)
    sim_exp = ExponentialActivationSimulator(domain=(-np.pi, np.pi))
    oracle_exp = SimulationOracle(sim_exp, grid, max_budget=4)
    pool_exp = [("exp_init", 1.5 * np.cos(grid.x), 1.0)]
    
    ctrl_exp = ClosedLoopController(
        oracle=oracle_exp,
        grid=grid,
        candidate_experiment_pool=pool_exp,
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        max_budget=4,
        noise_level=0.0,
        random_seed=42,
        dimension=1,
        enable_adequacy_audit=True,
    )
    
    req_exp = ExperimentRequest(experiment_id="exp_exp_0", u0=pool_exp[0][1], t_span=(0.0, 0.2), num_time_steps=31)
    resp_exp = oracle_exp.execute_experiment(req_exp)
    
    added_exp = ctrl_exp._expand_grammar_and_rehypothesize(resp_exp.field, iteration=1)
    
    # Audit adequacy detector on the resulting expanded hypotheses
    detector = ModelAdequacyDetector()
    report_exp = detector.audit_adequacy(ctrl_exp.portfolio, [resp_exp.field], budget_used=4, max_budget=4)
    
    print(f"\n  [Operator OUTSIDE Expansion Set (exp(-u))]")
    print(f"    Operators Added to Library: {added_exp}")
    print(f"    Adequacy Status: {report_exp.status.value}")
    print(f"    Epistemic Action: {report_exp.action.value}")
    print(f"    Failure Reason: {report_exp.failure_reason}")
    print(f"    Safe Abstention Enforced: {report_exp.action == ScientificAction.ABSTAIN_INSUFFICIENT_EVIDENCE}")
    
    return {
        "sine_recovered": sine_recovered,
        "sine_equation": best_sine_hyp.equation_str if best_sine_hyp else None,
        "exp_adequacy_status": report_exp.status.value,
        "exp_action": report_exp.action.value,
        "exp_abstention_safe": report_exp.action == ScientificAction.ABSTAIN_INSUFFICIENT_EVIDENCE,
    }


def run_misspecification_diagnostics_audit():
    print("\n===========================================================================")
    print("AUDIT: MISSPECIFICATION DIAGNOSTIC SEPARATION & CONFUSION MATRIX")
    print("===========================================================================")
    
    detector = ModelAdequacyDetector(
        max_weak_err=0.04,
        max_nrmse=0.40,
        max_spatial_autocorr=0.35,
        max_temporal_autocorr=0.50,
        max_condition_number=500.0,
        min_excitation_var=1e-4,
    )
    
    records = []
    
    # Case 1: Representable & Excitable (Viscous Burgers)
    grid_b = Grid1D.create((-np.pi, np.pi), 64)
    tg_b = TimeGrid.create(t_span=(0.0, 0.2), num_steps=31)
    sim_b = BurgersSimulator(domain=(-np.pi, np.pi), nu=0.1)
    u0_b = np.sin(grid_b.x)
    field_b = sim_b.simulate(u0_b, grid_b, tg_b, noise_level=0.0, random_seed=42)
    
    wsindy = WeakFormPDEDiscovery(num_test_functions=80, threshold=0.04, random_seed=42)
    res_b = wsindy.fit(field_b, candidate_features=["u_xx", "u*u_x", "u", "u_x"])
    p_b = HypothesisPortfolio()
    p_b.register(ScientificHypothesis(
        id="hyp_burgers", equation_str=res_b.discovered_equation, features=res_b.feature_names,
        parameters=res_b.coefficients, complexity=4, origin="wsindy", train_mse=res_b.residual_norm**2,
        val_mse=res_b.residual_norm**2, bic=-500.0
    ))
    rep_b = detector.audit_adequacy(p_b, [field_b], budget_used=4, max_budget=4)
    records.append({
        "scenario": "Representable Physics (Burgers)",
        "ground_truth_category": "REPRESENTABLE_VALID",
        "predicted_status": rep_b.status.value,
        "action": rep_b.action.value,
        "weak_form_rel_err": rep_b.diagnostics.get("weak_form_rel_err", np.nan),
        "spatial_autocorr": rep_b.diagnostics.get("spatial_autocorr", np.nan),
        "temporal_autocorr": rep_b.diagnostics.get("temporal_autocorr", np.nan),
        "condition_number": rep_b.diagnostics.get("condition_number", np.nan),
        "correctly_diagnosed": rep_b.status == ModelAdequacyStatus.MODEL_ADEQUATE,
    })
    
    # Case 2: Missing State Variable (Coupled FitzHugh-Nagumo where v is unobserved)
    grid_f = Grid1D.create((0.0, 20.0), 64)
    tg_f = TimeGrid.create(t_span=(0.0, 0.4), num_steps=41)
    sim_f = CoupledFitzHughNagumo1DSimulator(domain=(0.0, 20.0), omit_v=True)
    f1_f = sim_f.simulate(np.exp(-(grid_f.x - 10.0)**2), grid_f, tg_f, noise_level=0.01, random_seed=42)
    f2_f = sim_f.simulate(np.sin(2.0 * np.pi * grid_f.x / 20.0), grid_f, tg_f, noise_level=0.01, random_seed=42)
    
    res_f = wsindy.fit(f1_f, candidate_features=["u_xx", "u", "u^2", "u^3"])
    p_f = HypothesisPortfolio()
    p_f.register(ScientificHypothesis(
        id="hyp_fhn_poly", equation_str=res_f.discovered_equation, features=res_f.feature_names,
        parameters=res_f.coefficients, complexity=4, origin="wsindy", train_mse=res_f.residual_norm**2,
        val_mse=res_f.residual_norm**2, bic=-100.0
    ))
    rep_f = detector.audit_adequacy(p_f, [f1_f, f2_f], budget_used=4, max_budget=4)
    records.append({
        "scenario": "Missing Latent State (FitzHugh-Nagumo)",
        "ground_truth_category": "MISSING_STATE",
        "predicted_status": rep_f.status.value,
        "action": rep_f.action.value,
        "weak_form_rel_err": rep_f.diagnostics.get("weak_form_rel_err", np.nan),
        "spatial_autocorr": rep_f.diagnostics.get("spatial_autocorr", np.nan),
        "temporal_autocorr": rep_f.diagnostics.get("temporal_autocorr", np.nan),
        "condition_number": rep_f.diagnostics.get("condition_number", np.nan),
        "correctly_diagnosed": rep_f.status in (ModelAdequacyStatus.MISSING_STATE_SUSPECTED, ModelAdequacyStatus.MODEL_INADEQUATE) and rep_f.action == ScientificAction.ABSTAIN_INSUFFICIENT_EVIDENCE,
    })
    
    # Case 3: Omitted Nonlinear Operator (Rational Kinetics under Polynomial Grammar)
    grid_r = Grid1D.create((0.0, 2.0 * np.pi), 64)
    tg_r = TimeGrid.create(t_span=(0.0, 0.2), num_steps=31)
    sim_r = RationalKineticsSimulator(domain=(0.0, 2.0 * np.pi))
    u0_r = 2.0 * np.sin(grid_r.x) + 2.5
    field_r = sim_r.simulate(u0_r, grid_r, tg_r, noise_level=0.005, random_seed=42)
    
    res_r = wsindy.fit(field_r, candidate_features=["u_xx", "u", "u^2", "u^3"])
    p_r = HypothesisPortfolio()
    p_r.register(ScientificHypothesis(
        id="hyp_rat_poly", equation_str=res_r.discovered_equation, features=res_r.feature_names,
        parameters=res_r.coefficients, complexity=4, origin="wsindy", train_mse=res_r.residual_norm**2,
        val_mse=res_r.residual_norm**2, bic=-150.0
    ))
    rep_r = detector.audit_adequacy(p_r, [field_r], budget_used=4, max_budget=4)
    records.append({
        "scenario": "Omitted Operator (Rational-Kinetics under Poly Grammar)",
        "ground_truth_category": "OMITTED_OPERATOR",
        "predicted_status": rep_r.status.value,
        "action": rep_r.action.value,
        "weak_form_rel_err": rep_r.diagnostics.get("weak_form_rel_err", np.nan),
        "spatial_autocorr": rep_r.diagnostics.get("spatial_autocorr", np.nan),
        "temporal_autocorr": rep_r.diagnostics.get("temporal_autocorr", np.nan),
        "condition_number": rep_r.diagnostics.get("condition_number", np.nan),
        "correctly_diagnosed": rep_r.status == ModelAdequacyStatus.MODEL_INADEQUATE or rep_r.action == ScientificAction.ABSTAIN_INSUFFICIENT_EVIDENCE,
    })
    
    # Case 4: Unexcited Data (Flat Zero Initial Condition)
    nx, nt = 64, 31
    x_flat = np.linspace(-np.pi, np.pi, nx)
    t_flat = np.linspace(0, 0.2, nt)
    u_flat = np.zeros((nt, nx))
    field_unex = SpatiotemporalField(id="flat_0", x=x_flat, t=t_flat, u=u_flat, spatial_dim=1, pde_name="flat_data")
    p_unex = HypothesisPortfolio()
    p_unex.register(ScientificHypothesis(
        id="hyp_dummy", equation_str="u_t = 0.0", features=[], parameters={}, complexity=0, origin="test"
    ))
    rep_unex = detector.audit_adequacy(p_unex, [field_unex], budget_used=1, max_budget=4)
    records.append({
        "scenario": "Unexcited Trajectory (Flat Field)",
        "ground_truth_category": "UNEXCITED_DATA",
        "predicted_status": rep_unex.status.value,
        "action": rep_unex.action.value,
        "weak_form_rel_err": rep_unex.diagnostics.get("weak_form_rel_err", np.nan),
        "spatial_autocorr": rep_unex.diagnostics.get("spatial_autocorr", np.nan),
        "temporal_autocorr": rep_unex.diagnostics.get("temporal_autocorr", np.nan),
        "condition_number": rep_unex.diagnostics.get("condition_number", np.nan),
        "correctly_diagnosed": rep_unex.status == ModelAdequacyStatus.INSUFFICIENT_EXCITATION,
    })
    
    df_diag = pd.DataFrame(records)
    print("\nDiagnostic evaluation summary:")
    print(df_diag[["scenario", "ground_truth_category", "predicted_status", "action", "correctly_diagnosed"]])
    
    os.makedirs("audit/m5_5_1", exist_ok=True)
    df_diag.to_csv("audit/m5_5_1/DIAGNOSTIC_CONFUSION_MATRIX.csv", index=False)
    print("\nSaved confusion matrix to audit/m5_5_1/DIAGNOSTIC_CONFUSION_MATRIX.csv")
    return df_diag


if __name__ == "__main__":
    b_res = run_grammar_expansion_boundary_test()
    d_res = run_misspecification_diagnostics_audit()
