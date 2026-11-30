"""
Project NOMOS — Milestone M5.7: Confirmatory Benchmark Runner
Executes sealed benchmark across 8 independent PDE families x 10 random seeds = 80 episodes
under 4 strictly matched experimental conditions (320 runs total):
1. BIC_ONLY: enable_adequacy_audit=False, strategy=GREEDY_DISAGREEMENT
2. PASSIVE_ADEQUACY: enable_adequacy_audit=True, strategy=RANDOM
3. ACTIVE_CRITICISM: enable_adequacy_audit=True, strategy=ACTIVE_MODEL_CRITICISM
4. SPACE_FILLING: enable_adequacy_audit=True, strategy=FIXED

Outputs:
- audit/m5_7/SEALED_CONFIRMATORY_RESULTS.csv
- audit/m5_7/MUTUALLY_EXCLUSIVE_DECISIONS.csv
- audit/m5_7/PAIRED_COMPARISONS.csv
- audit/m5_7/RISK_COVERAGE.csv
"""

import sys
import os
import time
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple, Optional

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.acquisition import AcquisitionStrategy
from experiments.m5_7.benchmarks import (
    AllenCahnSimulator,
    FisherKPPModifiedSimulator,
    SwiftHohenbergSimulator,
    ViscousConservationLawSimulator,
    VariableCoeffDiffusionSimulator,
    HiddenInhibitorSimulator,
    SineDiffusionSimulator,
    CahnHilliardSimulator,
    build_benchmark_pool,
)


def check_m5_7_ground_truth(family_name: str, hyp_params: Optional[Dict[str, float]]) -> bool:
    """
    Sealed Evaluator: checks if recovered support and coefficients match true physical laws.
    Isolated from discovery agent and controller.
    """
    if not hyp_params:
        return False

    # Filter out inactive terms (|c| < 1e-3)
    active = {k: v for k, v in hyp_params.items() if abs(v) > 1e-3}
    keys = set(active.keys())

    if family_name == "Allen-Cahn":
        # True: u_t = 0.10*u_xx + 1.0*u - 1.0*u^3
        if keys != {"u_xx", "u", "u^3"}:
            return False
        return (
            abs(active["u_xx"] - 0.10) <= 0.04
            and abs(active["u"] - 1.0) <= 0.35
            and abs(active["u^3"] - (-1.0)) <= 0.35
        )

    elif family_name == "Fisher-KPP":
        # True: u_t = 0.10*u_xx + 1.0*u - 2.0*u^2 + 1.0*u^3
        if keys != {"u_xx", "u", "u^2", "u^3"}:
            return False
        return (
            abs(active["u_xx"] - 0.10) <= 0.04
            and abs(active["u"] - 1.0) <= 0.35
            and abs(active["u^2"] - (-2.0)) <= 0.50
            and abs(active["u^3"] - 1.0) <= 0.40
        )

    elif family_name == "Swift-Hohenberg":
        # True: u_t = -0.5*u - 2.0*u_xx - 1.0*u_xxxx - 1.0*u^3
        if keys != {"u", "u_xx", "u_xxxx", "u^3"}:
            return False
        return (
            abs(active["u"] - (-0.50)) <= 0.25
            and abs(active["u_xx"] - (-2.0)) <= 0.50
            and abs(active["u_xxxx"] - (-1.0)) <= 0.40
            and abs(active["u^3"] - (-1.0)) <= 0.35
        )

    elif family_name == "Sine-Diffusion":
        # True: u_t = 0.10*u_xx - 1.0*sin(u)
        # Only correct if proposed via autonomous grammar expansion
        if keys != {"u_xx", "sin(u)"}:
            return False
        return (
            abs(active["u_xx"] - 0.10) <= 0.04
            and abs(active["sin(u)"] - (-1.0)) <= 0.35
        )

    elif family_name in ["Viscous-Conservation", "Variable-Coeff", "Hidden-Inhibitor", "Cahn-Hilliard"]:
        # Class B systems with structural misspecification in frozen candidate grammar.
        # Any confident identification under standard grammar is false!
        return False

    return False


def classify_m5_7_outcome(
    math_class: str,
    identified: bool,
    is_correct: bool,
    status_str: str,
    expanded_grammar: bool,
) -> str:
    """Mutually exclusive outcome classification."""
    if status_str == "NUMERICAL_INVALIDITY":
        return "NF"
    if identified:
        if is_correct:
            return "CCLI"
        else:
            return "WCLI"
    else:
        if math_class == "A":
            return "IADE" # Inappropriate abstention on representable system
        else:
            return "UGE"  # Correct abstention on unrepresentable / inadequate system


def build_m5_7_benchmark_specs() -> List[Dict[str, Any]]:
    grid_per = Grid1D.create((0.0, 2.0 * np.pi), 64)

    return [
        {
            "name": "Allen-Cahn",
            "class": "A",
            "sim": AllenCahnSimulator(eps=0.10),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("mild_sine", 0.5 * np.sin(grid_per.x), 1.0),
                ("multi_mode", 1.1 * np.sin(grid_per.x) + 0.6 * np.cos(2.0 * grid_per.x), 1.0),
                ("high_amp", 1.8 * np.sin(2.0 * grid_per.x) + 0.4 * np.cos(grid_per.x), 1.0),
                ("mixed_wave", 1.4 * np.cos(grid_per.x) - 0.7 * np.sin(3.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Fisher-KPP",
            "class": "A",
            "sim": FisherKPPModifiedSimulator(D=0.10, r=1.0),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("low_front", 0.4 + 0.2 * np.cos(grid_per.x), 1.0),
                ("mid_front", 0.5 + 0.3 * np.cos(grid_per.x + 0.5), 1.0),
                ("multi_front", 0.45 + 0.25 * np.cos(2.0 * grid_per.x), 1.0),
                ("steep_front", 0.5 + 0.35 * np.sin(grid_per.x), 1.0),
            ],
        },
        {
            "name": "Swift-Hohenberg",
            "class": "A",
            "sim": SwiftHohenbergSimulator(r=0.5),
            "grid": grid_per,
            "library": ["u", "u_xx", "u_xxxx", "u^3", "u*u_x"],
            "pool": [
                ("single_mode", 0.4 * np.sin(grid_per.x), 1.0),
                ("bi_mode", 0.5 * np.sin(grid_per.x) + 0.2 * np.cos(2.0 * grid_per.x), 1.0),
                ("pattern_seed", 0.6 * np.cos(grid_per.x) - 0.2 * np.sin(3.0 * grid_per.x), 1.0),
                ("high_pattern", 0.7 * np.sin(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Viscous-Conservation",
            "class": "B",
            "sim": ViscousConservationLawSimulator(nu=0.05),
            "grid": grid_per,
            "library": ["u_xx", "u*u_x", "u", "u^2", "u^3"],
            "pool": [
                ("smooth_wave", 0.4 * np.sin(grid_per.x), 1.0),
                ("two_wave", 0.5 * np.sin(grid_per.x) + 0.3 * np.cos(2.0 * grid_per.x), 1.0),
                ("steep_wave", 0.6 * np.sin(2.0 * grid_per.x) - 0.2 * np.sin(grid_per.x), 1.0),
                ("asym_wave", 0.5 * np.cos(grid_per.x) + 0.3 * np.sin(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Variable-Coeff",
            "class": "B",
            "sim": VariableCoeffDiffusionSimulator(D=0.10, alpha=0.50),
            "grid": grid_per,
            "library": ["u_xx", "u_x", "u", "u*u_x", "u^2"],
            "pool": [
                ("cosine_wave", 0.6 * np.cos(grid_per.x), 1.0),
                ("sine_wave", 0.7 * np.sin(grid_per.x), 1.0),
                ("double_mode", 0.5 * np.cos(grid_per.x) + 0.4 * np.sin(2.0 * grid_per.x), 1.0),
                ("perturbed", 0.8 * np.cos(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Hidden-Inhibitor",
            "class": "B",
            "sim": HiddenInhibitorSimulator(Du=0.10, eps=0.05),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("pulse_a", 0.5 * np.cos(grid_per.x), 1.0),
                ("pulse_b", 0.7 * np.sin(grid_per.x), 1.0),
                ("multi_pulse", 0.6 * np.cos(grid_per.x) + 0.3 * np.sin(2.0 * grid_per.x), 1.0),
                ("high_excite", 0.8 * np.sin(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Sine-Diffusion",
            "class": "B",
            "sim": SineDiffusionSimulator(D=0.10, beta=1.0),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("mild_sine", 0.6 * np.sin(grid_per.x), 1.0),
                ("mod_sine", 1.0 * np.sin(grid_per.x) + 0.4 * np.cos(2.0 * grid_per.x), 1.0),
                ("large_sine", 1.8 * np.sin(grid_per.x), 1.0),
                ("multi_sine", 1.5 * np.cos(grid_per.x) - 0.5 * np.sin(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Cahn-Hilliard",
            "class": "B",
            "sim": CahnHilliardSimulator(gamma=0.01),
            "grid": grid_per,
            "library": ["u_xx", "u_xxxx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("ch_mode1", 0.5 * np.sin(grid_per.x), 1.0),
                ("ch_mode2", 0.6 * np.cos(2.0 * grid_per.x), 1.0),
                ("ch_mix", 0.5 * np.sin(grid_per.x) + 0.3 * np.cos(3.0 * grid_per.x), 1.0),
                ("ch_high", 0.7 * np.sin(2.0 * grid_per.x) - 0.2 * np.cos(grid_per.x), 1.0),
            ],
        },
    ]


def run_episode_m5_7(
    spec: Dict[str, Any],
    condition_name: str,
    strategy: AcquisitionStrategy,
    enable_adequacy: bool,
    seed: int,
) -> Dict[str, Any]:
    """Execute a single experimental episode under specified condition."""
    sim = spec["sim"]
    grid = spec["grid"]
    pool = spec["pool"]
    lib = spec["library"]
    sys_name = spec["name"]
    math_class = spec["class"]

    oracle = SimulationOracle(sim, grid, max_budget=4)
    ctrl = ClosedLoopController(
        oracle=oracle,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=strategy,
        max_budget=4,
        noise_level=0.01,
        random_seed=seed,
        dimension=1,
        candidate_library=lib,
        enable_adequacy_audit=enable_adequacy,
    )

    t0 = time.perf_counter()
    try:
        ep = ctrl.run_investigation()
        dur = time.perf_counter() - t0
        id_bool = ep.winning_hypothesis is not None
        params = ep.winning_hypothesis.parameters if id_bool else None
        corr_bool = check_m5_7_ground_truth(sys_name, params)
        expanded_bool = len(ctrl.candidate_library) > len(lib)
        outcome = classify_m5_7_outcome(math_class, id_bool, corr_bool, ep.status.value, expanded_bool)
        eq_str = ep.winning_hypothesis.equation_str if id_bool else "ABSTAIN"
        last_meta = ep.trace[-1].metadata if ep.trace else {}
    except Exception as e:
        dur = time.perf_counter() - t0
        id_bool, corr_bool, expanded_bool, outcome, eq_str = False, False, False, "NF", f"NF: {str(e)[:40]}"
        last_meta = {}

    adeq_dict = last_meta.get("adequacy_report", last_meta) if isinstance(last_meta, dict) else {}
    conf_score = adeq_dict.get("confidence_score", 0.0) if enable_adequacy else (1.0 if id_bool else 0.0)
    diag = adeq_dict.get("diagnostics", {})

    return {
        "family": sys_name,
        "math_class": math_class,
        "seed": seed,
        "condition": condition_name,
        "strategy": strategy.name,
        "enable_adequacy": enable_adequacy,
        "identified": id_bool,
        "correct": corr_bool,
        "outcome": outcome,
        "equation": eq_str,
        "queries_used": oracle.query_count,
        "duration_seconds": round(dur, 4),
        "confidence_score": round(float(conf_score), 4),
        "weak_form_rel_err": round(float(diag.get("weak_form_rel_err", np.nan)), 6),
        "vector_field_nrmse": round(float(diag.get("vector_field_nrmse", np.nan)), 6),
        "condition_number": round(float(diag.get("condition_number", np.nan)), 2),
        "spatial_autocorr": round(float(diag.get("spatial_autocorr", np.nan)), 4),
        "temporal_autocorr": round(float(diag.get("temporal_autocorr", np.nan)), 4),
    }


def run_benchmark():
    print("===========================================================================")
    print("NOMOS M5.7: CONFIRMATORY BENCHMARK (8 FAMILIES x 10 SEEDS x 4 CONDITIONS)")
    print("===========================================================================")
    specs = build_m5_7_benchmark_specs()
    seeds = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]

    conditions = [
        ("BIC_ONLY", AcquisitionStrategy.GREEDY_DISAGREEMENT, False),
        ("PASSIVE_ADEQUACY", AcquisitionStrategy.RANDOM, True),
        ("ACTIVE_CRITICISM", AcquisitionStrategy.ACTIVE_MODEL_CRITICISM, True),
        ("SPACE_FILLING", AcquisitionStrategy.FIXED, True),
    ]

    all_results = []
    t_start = time.perf_counter()

    for spec in specs:
        sys_name = spec["name"]
        print(f"\n>>> Running Benchmark Family: {sys_name} (Class {spec['class']}) <<<")
        for seed in seeds:
            for cond_name, strat, adeq in conditions:
                res = run_episode_m5_7(spec, cond_name, strat, adeq, seed)
                all_results.append(res)
                print(f"[{sys_name:18s} | Seed {seed:3d} | {cond_name:16s}] -> {res['outcome']:4s} | q={res['queries_used']} | conf={res['confidence_score']:.3f} | eq: {res['equation'][:35]}")

    total_time = time.perf_counter() - t_start
    print(f"\n===========================================================================")
    print(f"BENCHMARK COMPLETE: 320 runs in {total_time:.2f} seconds ({total_time/60.0:.2f} minutes)")
    print(f"===========================================================================")

    df_raw = pd.DataFrame(all_results)
    df_raw.to_csv("audit/m5_7/SEALED_CONFIRMATORY_RESULTS.csv", index=False)
    print("Saved audit/m5_7/SEALED_CONFIRMATORY_RESULTS.csv")

    # Generate Mutually Exclusive Decisions Summary
    decision_summary = df_raw.groupby(["condition", "family", "outcome"]).size().unstack(fill_value=0)
    decision_summary.to_csv("audit/m5_7/MUTUALLY_EXCLUSIVE_DECISIONS.csv")
    print("Saved audit/m5_7/MUTUALLY_EXCLUSIVE_DECISIONS.csv")

    # Generate Paired Comparisons (BIC_ONLY vs ACTIVE_CRITICISM vs PASSIVE_ADEQUACY vs SPACE_FILLING)
    paired_list = []
    for (family, seed), grp in df_raw.groupby(["family", "seed"]):
        c_bic = grp[grp["condition"] == "BIC_ONLY"].iloc[0]
        c_act = grp[grp["condition"] == "ACTIVE_CRITICISM"].iloc[0]
        c_pas = grp[grp["condition"] == "PASSIVE_ADEQUACY"].iloc[0]
        c_spc = grp[grp["condition"] == "SPACE_FILLING"].iloc[0]

        paired_list.append({
            "family": family,
            "seed": seed,
            "math_class": c_bic["math_class"],
            "bic_outcome": c_bic["outcome"],
            "bic_queries": c_bic["queries_used"],
            "bic_confidence": c_bic["confidence_score"],
            "passive_outcome": c_pas["outcome"],
            "passive_queries": c_pas["queries_used"],
            "passive_confidence": c_pas["confidence_score"],
            "active_outcome": c_act["outcome"],
            "active_queries": c_act["queries_used"],
            "active_confidence": c_act["confidence_score"],
            "space_outcome": c_spc["outcome"],
            "space_queries": c_spc["queries_used"],
            "space_confidence": c_spc["confidence_score"],
        })

    df_paired = pd.DataFrame(paired_list)
    df_paired.to_csv("audit/m5_7/PAIRED_COMPARISONS.csv", index=False)
    print("Saved audit/m5_7/PAIRED_COMPARISONS.csv")

    # Generate Risk-Coverage Table across tau in [0.0, 0.95]
    thresholds = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
    risk_cov_rows = []

    for cond_name in ["BIC_ONLY", "PASSIVE_ADEQUACY", "ACTIVE_CRITICISM", "SPACE_FILLING"]:
        sub = df_raw[df_raw["condition"] == cond_name]
        n_total = len(sub)

        for tau in thresholds:
            # Predict if confidence >= tau and not abstained
            # Under BIC_ONLY, all identified are certified with confidence 1.0
            predicted = sub[sub["confidence_score"] >= tau]
            n_cov = len(predicted)
            cov_rate = n_cov / n_total

            n_correct = len(predicted[predicted["correct"] == True])
            n_wrong = len(predicted[predicted["outcome"] == "WCLI"])

            selective_risk = n_wrong / (n_cov + 1e-12) if n_cov > 0 else 0.0
            empirical_fcr = n_wrong / n_total

            risk_cov_rows.append({
                "condition": cond_name,
                "tau": tau,
                "coverage_count": n_cov,
                "coverage_rate": round(cov_rate, 4),
                "correct_count": n_correct,
                "wrong_count": n_wrong,
                "selective_risk": round(selective_risk, 4),
                "false_confident_rate": round(empirical_fcr, 4),
            })

    df_risk = pd.DataFrame(risk_cov_rows)
    df_risk.to_csv("audit/m5_7/RISK_COVERAGE.csv", index=False)
    print("Saved audit/m5_7/RISK_COVERAGE.csv")


if __name__ == "__main__":
    run_benchmark()
