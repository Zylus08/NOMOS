"""
NOMOS M5.6.1: Real Risk-Coverage Reanalysis, Passive Adequacy Baseline & Calibration Transfer
Computes all risk-coverage curves, matched-coverage comparisons, sequential per-query
histories, and OOD calibration transfer strictly from REAL executed episodes.
"""

import sys
import os
import json
import numpy as np
import pandas as pd
from scipy.stats import beta
from typing import Dict, List, Any, Tuple

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.model_adequacy import ModelAdequacyDetector, ScientificAction
from nomos.closed_loop.portfolio import HypothesisPortfolio, ScientificHypothesis
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from nomos.pde.weak_form import WeakFormPDEDiscovery
from experiments.m5_5.run_grammar_incompleteness import SineDiffusionSimulator, RationalKineticsSimulator
from experiments.m5_6_1.run_authoritative_benchmark import (
    build_system_specs,
    check_equation_correctness,
    classify_outcome,
)


def clopper_pearson(k: int, n: int, conf: float = 0.95) -> Tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    a = 1.0 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1.0 - a / 2.0, k + 1, n - k))
    return round(lo, 4), round(hi, 4)


def run_passive_adequacy_and_risk_coverage():
    print("===========================================================================")
    print("M5.6.1: REAL RISK-COVERAGE & PASSIVE ADEQUACY BASELINE AUDIT")
    print("===========================================================================")
    df_auth = pd.read_csv("audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv")
    # Valid non-NF episodes (70 episodes across 7 families)
    df_valid = df_auth[df_auth["m561_outcome"] != "NF"].copy()
    print(f"Total episodes: {len(df_auth)} | Numerically valid episodes: {len(df_valid)} (Excluded {len(df_auth) - len(df_valid)} NF Porous Medium runs)")

    # Run REAL Passive Adequacy (GREEDY_DISAGREEMENT + enable_adequacy_audit=True) on the 70 valid episodes
    specs = {s["name"]: s for s in build_system_specs() if s["name"] != "Porous Medium Diffusion"}
    passive_rows = []
    for _, row in df_valid.iterrows():
        spec = specs[row["system_name"]]
        oracle_p = SimulationOracle(spec["sim"], spec["grid"], max_budget=4)
        ctrl_p = ClosedLoopController(
            oracle=oracle_p,
            grid=spec["grid"],
            candidate_experiment_pool=spec["pool"],
            strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
            max_budget=4,
            noise_level=0.01,
            random_seed=int(row["seed"]),
            dimension=1,
            candidate_library=spec["library"],
            enable_adequacy_audit=True,
        )
        ep_p = ctrl_p.run_investigation()
        id_p = ep_p.winning_hypothesis is not None
        params_p = ep_p.winning_hypothesis.parameters if id_p else None
        corr_p = check_equation_correctness(row["system_name"], params_p)
        expanded_p = len(ctrl_p.candidate_library) > len(spec["library"])
        out_p = classify_outcome(row["mathematical_class"], id_p, corr_p, ep_p.status.value, expanded_p)
        passive_rows.append({
            "episode_id": row["episode_id"],
            "system_name": row["system_name"],
            "mathematical_class": row["mathematical_class"],
            "seed": row["seed"],
            "passive_identified": id_p,
            "passive_correct": corr_p,
            "passive_outcome": out_p,
            "passive_queries": oracle_p.query_count,
        })

    df_pass = pd.DataFrame(passive_rows)
    df_pass.to_csv("audit/m5_6_1/PASSIVE_ADEQUACY_EPISODES.csv", index=False)

    # Summarize all real policies on the exact same 70 valid episodes
    policies = []

    def add_policy(name: str, id_mask: np.ndarray, corr_mask: np.ndarray, queries: float):
        n_total = len(id_mask)
        n_id = int(np.sum(id_mask))
        n_ccli = int(np.sum(id_mask & corr_mask))
        n_icli = int(np.sum(id_mask & (~corr_mask)))
        cov = n_id / n_total
        risk = (n_icli / n_id) if n_id > 0 else 0.0
        lo, hi = clopper_pearson(n_icli, n_id) if n_id > 0 else (0.0, 0.0)
        policies.append({
            "policy_name": name,
            "n_evaluated": n_total,
            "n_identified": n_id,
            "n_correct_id": n_ccli,
            "n_incorrect_id": n_icli,
            "coverage": round(cov, 4),
            "selective_risk": round(risk, 4),
            "risk_ci_95_low": lo,
            "risk_ci_95_high": hi,
            "avg_queries": round(float(queries), 2),
        })

    # 1. Always-Abstain Control
    add_policy("Always-Abstain Control", np.zeros(len(df_valid), dtype=bool), np.zeros(len(df_valid), dtype=bool), 1.0)
    # 2. BIC-Only Baseline (M5.4)
    add_policy("BIC-Only Stopping (M5.4)", df_valid["m54_identified"].values, df_valid["m54_correct"].values, df_valid["m54_queries"].mean())
    # 3. NOMOS Passive Adequacy
    add_policy("NOMOS Passive Adequacy", df_pass["passive_identified"].values, df_pass["passive_correct"].values, df_pass["passive_queries"].mean())
    # 4. NOMOS Active Model Criticism (M5.6.1)
    add_policy("NOMOS Active Model Criticism", df_valid["m561_identified"].values, df_valid["m561_correct"].values, df_valid["m561_queries"].mean())

    # 5. Confidence-threshold sweep on NOMOS Active Model Criticism
    for tau in [0.0, 0.25, 0.50, 0.70, 0.85]:
        mask_tau = df_valid["m561_identified"].values & (df_valid["confidence_score"].fillna(1.0).values >= tau)
        add_policy(f"NOMOS Active (tau>={tau:.2f})", mask_tau, df_valid["m561_correct"].values, df_valid["m561_queries"].mean())

    df_rc = pd.DataFrame(policies)
    df_rc.to_csv("audit/m5_6_1/CORRECTED_RISK_COVERAGE.csv", index=False)
    print(df_rc[["policy_name", "n_identified", "n_correct_id", "n_incorrect_id", "coverage", "selective_risk", "risk_ci_95_low", "risk_ci_95_high"]].to_string(index=False))
    return df_rc


def run_real_calibration_transfer():
    print("\n===========================================================================")
    print("M5.6.1: REAL OOD CALIBRATION TRANSFER AUDIT")
    print("===========================================================================")
    detector = ModelAdequacyDetector()
    ws = WeakFormPDEDiscovery(num_test_functions=60, threshold=0.04, random_seed=42)
    sim_burg = BurgersSimulator(domain=(0.0, 2.0 * np.pi), nu=0.1)
    sim_rat = RationalKineticsSimulator(domain=(0.0, 2.0 * np.pi))

    transfer_rows = []
    conditions = [
        ("Nominal (Gaussian, Nx=64, T=0.2)", 64, 0.2, 31, "gaussian"),
        ("Heavy-Tailed Noise (Student-t df=3)", 64, 0.2, 31, "student_t"),
        ("Coarse Grid (Nx=32)", 32, 0.2, 31, "gaussian"),
        ("Fine Grid (Nx=128)", 128, 0.2, 31, "gaussian"),
        ("Short Horizon (T=0.05)", 64, 0.05, 11, "gaussian"),
        ("Extended Horizon (T=0.80)", 64, 0.80, 61, "gaussian"),
    ]

    for label, nx, T, nt, noise_type in conditions:
        grid = Grid1D.create((0.0, 2.0 * np.pi), nx)
        tg = TimeGrid.create(t_span=(0.0, T), num_steps=nt)

        # 1. Representable Burgers (true law)
        f_b1 = sim_burg.simulate(np.sin(grid.x), grid, tg, noise_level=0.0, random_seed=42)
        f_b2 = sim_burg.simulate(1.2 * np.sin(grid.x) + 0.8 * np.cos(2 * grid.x), grid, tg, noise_level=0.0, random_seed=42)
        if noise_type == "student_t":
            rng = np.random.RandomState(42)
            f_b2 = SpatiotemporalField(
                id=f_b2.id, pde_name=f_b2.pde_name, x=f_b2.x, t=f_b2.t,
                u=f_b2.u + 0.01 * np.std(f_b2.u) * rng.standard_t(3, size=f_b2.u.shape),
                boundary_condition=f_b2.boundary_condition, spatial_dim=1
            )
        else:
            rng = np.random.RandomState(42)
            f_b2 = SpatiotemporalField(
                id=f_b2.id, pde_name=f_b2.pde_name, x=f_b2.x, t=f_b2.t,
                u=f_b2.u + 0.01 * np.std(f_b2.u) * rng.normal(size=f_b2.u.shape),
                boundary_condition=f_b2.boundary_condition, spatial_dim=1
            )

        h_burg = ScientificHypothesis(
            id="h_burg_true", equation_str="u_t = +0.1*u_xx - 1.0*u*u_x",
            features=["u_xx", "u*u_x"], parameters={"u_xx": 0.1, "u*u_x": -1.0},
            complexity=4, origin="true_model", val_mse=0.001
        )
        p_b = HypothesisPortfolio()
        p_b.register(h_burg)
        rep_b = detector.audit_adequacy(p_b, [f_b1, f_b2], budget_used=4, max_budget=4, noise_level=0.01)

        # 2. Misspecified Rational-Kinetics (polynomial fit)
        f_r = sim_rat.simulate(2.0 * np.sin(grid.x) + 2.5, grid, tg, noise_level=0.01, random_seed=42)
        res_r = ws.fit(f_r, candidate_features=["u_xx", "u", "u^2", "u^3"])
        p_r = HypothesisPortfolio()
        p_r.register(ScientificHypothesis(
            id="h_rat_poly", equation_str=res_r.discovered_equation, features=res_r.feature_names,
            parameters=res_r.coefficients, complexity=len(res_r.coefficients) * 2, origin="poly", val_mse=res_r.residual_norm**2
        ))
        rep_r = detector.audit_adequacy(p_r, [f_r], budget_used=4, max_budget=4, noise_level=0.01)

        transfer_rows.append({
            "condition": label,
            "burgers_weak_err": rep_b.diagnostics.get("weak_form_rel_err", np.nan),
            "burgers_accepted": rep_b.action == ScientificAction.IDENTIFY,
            "rational_weak_err": rep_r.diagnostics.get("weak_form_rel_err", np.nan),
            "rational_abstained": rep_r.action != ScientificAction.IDENTIFY,
        })

    df_tr = pd.DataFrame(transfer_rows)
    df_tr.to_csv("audit/m5_6_1/REAL_CALIBRATION_TRANSFER.csv", index=False)
    print(df_tr.to_string(index=False))
    return df_tr


if __name__ == "__main__":
    run_passive_adequacy_and_risk_coverage()
    run_real_calibration_transfer()
