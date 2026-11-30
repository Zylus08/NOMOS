"""
NOMOS M5.6.2 Authoritative Closed-Loop Benchmark Runner
Executes REAL SimulationOracle + ClosedLoopController + ModelAdequacyDetector
across 8 distinct PDE families x 10 seeds = 80 paired episodes under 3 conditions (240 runs total):
1. M5.4 Baseline: enable_adequacy_audit=False, strategy=GREEDY_DISAGREEMENT
2. Passive Adequacy: enable_adequacy_audit=True, strategy=GREEDY_DISAGREEMENT
3. Active Model Criticism: enable_adequacy_audit=True, strategy=ACTIVE_MODEL_CRITICISM

Includes:
- StablePorousMediumSimulator (recovering 10/10 previously failed Porous Medium runs)
- Mandatory adequacy checks without is_exact_match bypass
- Post-expansion holdout validation gate
- Monotonic, non-zero confidence scores in [0, 1]
- Risk-coverage threshold analysis across tau in [0.0, 0.95]
- Direct head-to-head attribution between Passive Adequacy and Active Criticism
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
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5.run_m5_benchmarks import build_kdv_pool, build_burgers_pool
from experiments.m5_5.run_grammar_incompleteness import (
    SineDiffusionSimulator,
    RationalKineticsSimulator,
    ExponentialActivationSimulator,
)
from experiments.m5_5.run_missing_state_experiments import CoupledFitzHughNagumo1DSimulator
from experiments.m5_6.run_adequacy_ablations_and_matched_coverage import NewellWhiteheadSegelSimulator
from experiments.m5_6_2.porous_medium_solver import StablePorousMediumSimulator


def check_equation_correctness(
    system_name: str,
    hyp_params: Optional[Dict[str, float]],
) -> bool:
    """Hidden evaluator: checks if recovered support and coefficients match ground truth."""
    if not hyp_params:
        return False
    # Filter out near-zero terms (< 1e-3)
    active = {k: v for k, v in hyp_params.items() if abs(v) > 1e-3}
    keys = set(active.keys())

    if system_name == "Korteweg-de Vries":
        # True: u_t = -6*u*u_x - 1*u_xxx
        if keys != {"u*u_x", "u_xxx"}:
            return False
        return abs(active["u*u_x"] - (-6.0)) <= 1.0 and abs(active["u_xxx"] - (-1.0)) <= 0.25

    elif system_name == "Viscous Burgers":
        # True: u_t = 0.1*u_xx - 1.0*u*u_x
        if keys != {"u_xx", "u*u_x"}:
            return False
        return abs(active["u_xx"] - 0.1) <= 0.03 and abs(active["u*u_x"] - (-1.0)) <= 0.25

    elif system_name == "Newell-Whitehead-Segel":
        # True: u_t = 0.1*u_xx + 1.0*u - 1.0*u^3
        if keys != {"u_xx", "u", "u^3"}:
            return False
        return (
            abs(active["u_xx"] - 0.1) <= 0.04
            and abs(active["u"] - 1.0) <= 0.3
            and abs(active["u^3"] - (-1.0)) <= 0.3
        )

    elif system_name == "Sine-Gordon Diffusion":
        # True: u_t = 0.1*u_xx - 1.0*sin(u)
        if "u_xx" not in keys or "sin(u)" not in keys:
            return False
        if len(keys) > 3:
            return False
        return abs(active["u_xx"] - 0.1) <= 0.04 and abs(active["sin(u)"] - (-1.0)) <= 0.3

    elif system_name == "Rational-Kinetics":
        # True: u_t = 0.05*u_xx + u/(1+u) - 0.5*u
        if not {"u_xx", "u/(1+u)", "u"}.issubset(keys):
            return False
        if len(keys) > 3:
            return False
        return (
            abs(active["u_xx"] - 0.05) <= 0.03
            and abs(active["u/(1+u)"] - 1.0) <= 0.3
            and abs(active["u"] - (-0.5)) <= 0.25
        )

    return False


def classify_outcome(
    math_class: str,
    identified: bool,
    is_correct: bool,
    status_str: str,
    expanded_grammar: bool,
) -> str:
    """Map episode result to mutually exclusive outcome codes."""
    if status_str == "NUMERICAL_INVALIDITY":
        return "NF"
    if identified:
        if is_correct:
            return "SGE" if (math_class == "B" and expanded_grammar) else "CCLI"
        else:
            return "ICLI"
    else:
        if math_class == "A":
            return "IADE"  # Unnecessary abstention on representable Class A
        elif math_class == "B":
            return "IADE" if expanded_grammar else "CADE"
        else:
            return "UGE" if expanded_grammar else "CADE"


def build_system_specs() -> List[Dict[str, Any]]:
    grid_kdv = Grid1D.create((-10.0, 10.0), 128)
    grid_per = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))

    return [
        {
            "name": "Korteweg-de Vries",
            "class": "A",
            "sim": sim_kdv,
            "grid": grid_kdv,
            "library": ["u*u_x", "u_xx", "u_xxx", "u_x", "u"],
            "pool": build_kdv_pool(sim_kdv, grid_kdv),
        },
        {
            "name": "Viscous Burgers",
            "class": "A",
            "sim": BurgersSimulator(domain=(0.0, 2.0 * np.pi), nu=0.1),
            "grid": grid_per,
            "library": ["u*u_x", "u_xx", "u_xxx", "u_x", "u"],
            "pool": [
                ("sine_1", 1.0 * np.sin(grid_per.x), 1.0),
                ("multi_freq", 1.2 * np.sin(grid_per.x) + 0.8 * np.cos(2.0 * grid_per.x), 1.0),
                ("steep_shock", 2.0 * np.sin(grid_per.x) - 0.7 * np.sin(3.0 * grid_per.x), 1.0),
                ("asymmetric", 1.5 * np.cos(grid_per.x) + 0.9 * np.sin(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Newell-Whitehead-Segel",
            "class": "A",
            "sim": NewellWhiteheadSegelSimulator(domain=(0.0, 2.0 * np.pi)),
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
            "name": "Sine-Gordon Diffusion",
            "class": "B",
            "sim": SineDiffusionSimulator(domain=(0.0, 2.0 * np.pi)),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("gentle_sine", 0.5 * np.sin(grid_per.x), 1.0),
                ("medium_wave", 1.4 * np.sin(2.0 * grid_per.x), 1.0),
                ("stress_high", 2.8 * np.sin(grid_per.x) + 0.6 * np.cos(2.0 * grid_per.x), 1.0),
                ("stress_multi", 2.6 * np.cos(2.0 * grid_per.x) - 0.8 * np.sin(3.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Rational-Kinetics",
            "class": "B",
            "sim": RationalKineticsSimulator(domain=(0.0, 2.0 * np.pi)),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("low_sat", 0.4 * np.sin(grid_per.x) + 0.6, 1.0),
                ("mid_sat", 1.2 * np.sin(2.0 * grid_per.x) + 1.5, 1.0),
                ("high_sat", 2.0 * np.sin(grid_per.x) + 2.5, 1.0),
                ("multi_sat", 1.8 * np.cos(2.0 * grid_per.x) + 2.2, 1.0),
            ],
        },
        {
            "name": "Exponential Combustion",
            "class": "C",
            "sim": ExponentialActivationSimulator(domain=(0.0, 2.0 * np.pi)),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("mild_comb", 0.4 * np.sin(grid_per.x), 1.0),
                ("mod_comb", 1.0 * np.cos(2.0 * grid_per.x), 1.0),
                ("hot_spot", 2.2 * np.sin(grid_per.x) + 0.5 * np.cos(3.0 * grid_per.x), 1.0),
                ("intense_comb", 2.5 * np.cos(grid_per.x) - 0.7 * np.sin(2.0 * grid_per.x), 1.0),
            ],
        },
        {
            "name": "Porous Medium Diffusion",
            "class": "C",
            "sim": StablePorousMediumSimulator(domain=(0.0, 2.0 * np.pi)),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("low_bump", 0.4 * np.sin(grid_per.x) + 1.0, 1.0),
                ("mid_bump", 1.0 * np.sin(2.0 * grid_per.x) + 1.5, 1.0),
                ("steep_front", 1.8 * np.sin(grid_per.x) + 2.2, 1.0),
                ("sharp_pulse", 1.6 * np.cos(2.0 * grid_per.x) + 2.0, 1.0),
            ],
        },
        {
            "name": "Coupled FitzHugh-Nagumo",
            "class": "C",
            "sim": CoupledFitzHughNagumo1DSimulator(domain=(0.0, 2.0 * np.pi), omit_v=True),
            "grid": grid_per,
            "library": ["u_xx", "u", "u^2", "u^3", "u*u_x"],
            "pool": [
                ("pulse_1", np.exp(-((grid_per.x - np.pi) ** 2)), 1.0),
                ("double_pulse", np.exp(-((grid_per.x - 1.5) ** 2)) + np.exp(-((grid_per.x - 4.5) ** 2)), 1.0),
                ("sine_excite", 1.5 * np.sin(grid_per.x), 1.0),
                ("high_excite", 2.2 * np.sin(2.0 * grid_per.x) + 0.5 * np.cos(grid_per.x), 1.0),
            ],
        },
    ]


def run_single_episode(
    sim: Any,
    grid: Grid1D,
    pool: List[Tuple[str, np.ndarray, float]],
    lib: List[str],
    strategy: AcquisitionStrategy,
    enable_adequacy: bool,
    seed: int,
    sys_name: str,
    math_class: str,
) -> Dict[str, Any]:
    """Execute a single closed-loop investigation episode and extract verified metadata."""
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
        corr_bool = check_equation_correctness(sys_name, params)
        expanded_bool = any(
            "expanded" in (step.metadata.get("origin", "") if hasattr(step, "metadata") else "")
            or (ep.winning_hypothesis and "expanded" in ep.winning_hypothesis.origin)
            for step in ep.trace
        ) or (len(ctrl.candidate_library) > len(lib))
        outcome = classify_outcome(math_class, id_bool, corr_bool, ep.status.value, expanded_bool)
        eq_str = ep.winning_hypothesis.equation_str if id_bool else "ABSTAIN"
        last_meta = ep.trace[-1].metadata if ep.trace else {}
        trace = ep.trace
    except Exception as e:
        dur = time.perf_counter() - t0
        id_bool, corr_bool, expanded_bool, outcome, eq_str = False, False, False, "NF", f"NF: {str(e)[:40]}"
        last_meta, trace = {}, []

    adeq_dict = last_meta.get("adequacy_report", last_meta) if isinstance(last_meta, dict) else {}
    diag = adeq_dict.get("diagnostics", {})
    conf_score = adeq_dict.get("confidence_score", 0.0)

    # Per-query history
    q_hist = [
        {
            "query": st.iteration,
            "exp": st.selected_experiment,
            "top_hyp": st.top_hypothesis,
            "adeq_status": st.metadata.get("status", st.identifiability_status) if isinstance(st.metadata, dict) else st.identifiability_status,
            "action": st.metadata.get("action", "UNKNOWN") if isinstance(st.metadata, dict) else "UNKNOWN",
        }
        for st in trace
    ]

    return {
        "identified": id_bool,
        "correct": corr_bool,
        "expanded": expanded_bool,
        "outcome": outcome,
        "equation": eq_str,
        "queries": oracle.query_count,
        "duration_seconds": round(dur, 4),
        "confidence_score": round(float(conf_score), 4),
        "weak_form_rel_err": round(float(diag.get("weak_form_rel_err", np.nan)), 6),
        "vector_field_nrmse": round(float(diag.get("vector_field_nrmse", np.nan)), 6),
        "condition_number": round(float(diag.get("condition_number", np.nan)), 2),
        "spatial_autocorr": round(float(diag.get("spatial_autocorr", np.nan)), 4),
        "temporal_autocorr": round(float(diag.get("temporal_autocorr", np.nan)), 4),
        "query_history_json": json.dumps(q_hist),
    }


def run_benchmark():
    print("===========================================================================")
    print("NOMOS M5.6.2: AUTHORITATIVE 80-EPISODE BENCHMARK (3 CONDITIONS: 240 RUNS)")
    print("===========================================================================")
    specs = build_system_specs()
    seeds = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]

    authoritative_rows = []
    paired_rows = []
    attribution_rows = []
    t_start = time.perf_counter()

    for spec in specs:
        sys_name = spec["name"]
        math_class = spec["class"]
        sim = spec["sim"]
        grid = spec["grid"]
        lib = spec["library"]
        pool = spec["pool"]

        print(f"\n--- Running Family: {sys_name} (Class {math_class}) ---")

        for seed in seeds:
            ep_id = f"m562_{sys_name[:4].lower()}_{seed}"

            # Condition 1: M5.4 Baseline
            res_m54 = run_single_episode(
                sim, grid, pool, lib,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                enable_adequacy=False,
                seed=seed, sys_name=sys_name, math_class=math_class,
            )

            # Condition 2: Passive Adequacy
            res_passive = run_single_episode(
                sim, grid, pool, lib,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                enable_adequacy=True,
                seed=seed, sys_name=sys_name, math_class=math_class,
            )

            # Condition 3: Active Model Criticism
            res_active = run_single_episode(
                sim, grid, pool, lib,
                strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
                enable_adequacy=True,
                seed=seed, sys_name=sys_name, math_class=math_class,
            )

            # Authoritative decision record (Active Criticism is the production decision engine)
            authoritative_rows.append({
                "episode_id": ep_id,
                "system_name": sys_name,
                "mathematical_class": math_class,
                "seed": seed,
                "is_representable_t1": math_class == "A",
                "is_representable_t2": math_class in ("A", "B"),
                "status": "IDENTIFIED" if res_active["identified"] else "ABSTAIN",
                "winning_hypothesis": res_active["equation"],
                "outcome_code": res_active["outcome"],
                "is_correct": res_active["correct"],
                "confidence_score": res_active["confidence_score"],
                "queries_used": res_active["queries"],
                "duration_seconds": res_active["duration_seconds"],
                "expanded_grammar": res_active["expanded"],
                "weak_form_rel_err": res_active["weak_form_rel_err"],
                "vector_field_nrmse": res_active["vector_field_nrmse"],
                "condition_number": res_active["condition_number"],
                "spatial_autocorr": res_active["spatial_autocorr"],
                "temporal_autocorr": res_active["temporal_autocorr"],
                "query_history_json": res_active["query_history_json"],
            })

            # Paired outcome record across all 3 conditions
            paired_rows.append({
                "episode_id": ep_id,
                "system_name": sys_name,
                "mathematical_class": math_class,
                "seed": seed,
                "m54_outcome": res_m54["outcome"],
                "m54_queries": res_m54["queries"],
                "m54_dur_s": res_m54["duration_seconds"],
                "passive_outcome": res_passive["outcome"],
                "passive_queries": res_passive["queries"],
                "passive_dur_s": res_passive["duration_seconds"],
                "passive_conf": res_passive["confidence_score"],
                "active_outcome": res_active["outcome"],
                "active_queries": res_active["queries"],
                "active_dur_s": res_active["duration_seconds"],
                "active_conf": res_active["confidence_score"],
            })

            attribution_rows.append({
                "episode_id": ep_id,
                "system_name": sys_name,
                "class": math_class,
                "seed": seed,
                "passive_fci": res_passive["outcome"] == "ICLI",
                "active_fci": res_active["outcome"] == "ICLI",
                "passive_correct": res_passive["outcome"] in ("CCLI", "SGE"),
                "active_correct": res_active["outcome"] in ("CCLI", "SGE"),
                "passive_queries": res_passive["queries"],
                "active_queries": res_active["queries"],
                "passive_conf": res_passive["confidence_score"],
                "active_conf": res_active["confidence_score"],
            })

            print(f"  Seed {seed:3d}: M5.4={res_m54['outcome']:4s} | Passive={res_passive['outcome']:4s}(conf={res_passive['confidence_score']:.2f}) | Active={res_active['outcome']:4s}(conf={res_active['confidence_score']:.2f})")

    elapsed = time.perf_counter() - t_start
    os.makedirs("audit/m5_6_2", exist_ok=True)

    df_auth = pd.DataFrame(authoritative_rows)
    df_auth.to_csv("audit/m5_6_2/AUTHORITATIVE_DECISIONS.csv", index=False)

    df_pair = pd.DataFrame(paired_rows)
    df_pair.to_csv("audit/m5_6_2/PAIRED_OUTCOMES.csv", index=False)

    df_attr = pd.DataFrame(attribution_rows)
    df_attr.to_csv("audit/m5_6_2/ATTRIBUTION_COMPARISON.csv", index=False)

    # Confusion Matrix
    cm_m54 = df_pair["m54_outcome"].value_counts().to_dict()
    cm_pas = df_pair["passive_outcome"].value_counts().to_dict()
    cm_act = df_pair["active_outcome"].value_counts().to_dict()
    outcomes_list = ["CCLI", "SGE", "ICLI", "CADE", "UGE", "IADE", "NF"]
    cm_rows = []
    for o in outcomes_list:
        cm_rows.append({
            "outcome_code": o,
            "m54_count": cm_m54.get(o, 0),
            "passive_count": cm_pas.get(o, 0),
            "active_count": cm_act.get(o, 0),
            "m54_pct": round(100.0 * cm_m54.get(o, 0) / len(df_pair), 2),
            "passive_pct": round(100.0 * cm_pas.get(o, 0) / len(df_pair), 2),
            "active_pct": round(100.0 * cm_act.get(o, 0) / len(df_pair), 2),
        })
    df_cm = pd.DataFrame(cm_rows)
    df_cm.to_csv("audit/m5_6_2/CONFUSION_MATRIX.csv", index=False)

    # Risk-Coverage Analysis across tau in [0.00, 0.95]
    thresholds = [0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
    rc_rows = []
    N = len(df_auth)

    for tau in thresholds:
        # For Active Criticism:
        # A model is accepted if status is IDENTIFIED and confidence >= tau
        active_accepted = df_auth[(df_auth["status"] == "IDENTIFIED") & (df_auth["confidence_score"] >= tau)]
        cov_act = len(active_accepted)
        cov_act_pct = round(100.0 * cov_act / N, 2)
        corr_act = len(active_accepted[active_accepted["is_correct"] == True])
        err_act = len(active_accepted[active_accepted["is_correct"] == False])
        sel_risk_act = round(100.0 * err_act / cov_act, 2) if cov_act > 0 else 0.0
        pop_risk_act = round(100.0 * err_act / N, 2)

        # For Passive Adequacy:
        passive_accepted = df_pair[(df_pair["passive_outcome"].isin(["CCLI", "SGE", "ICLI"])) & (df_pair["passive_conf"] >= tau)]
        cov_pas = len(passive_accepted)
        cov_pas_pct = round(100.0 * cov_pas / N, 2)
        err_pas = len(passive_accepted[passive_accepted["passive_outcome"] == "ICLI"])
        sel_risk_pas = round(100.0 * err_pas / cov_pas, 2) if cov_pas > 0 else 0.0
        pop_risk_pas = round(100.0 * err_pas / N, 2)

        rc_rows.append({
            "confidence_threshold": tau,
            "active_coverage_count": cov_act,
            "active_coverage_pct": cov_act_pct,
            "active_correct_count": corr_act,
            "active_error_count": err_act,
            "active_selective_risk_pct": sel_risk_act,
            "active_population_risk_pct": pop_risk_act,
            "passive_coverage_count": cov_pas,
            "passive_coverage_pct": cov_pas_pct,
            "passive_selective_risk_pct": sel_risk_pas,
            "passive_population_risk_pct": pop_risk_pas,
        })

    df_rc = pd.DataFrame(rc_rows)
    df_rc.to_csv("audit/m5_6_2/RISK_COVERAGE.csv", index=False)

    print(f"\n===========================================================================")
    print(f"BENCHMARK COMPLETE in {elapsed:.1f}s")
    print("===========================================================================")
    print("\nConfusion Matrix:")
    print(df_cm.to_string(index=False))
    print("\nRisk-Coverage Snapshot:")
    print(df_rc[df_rc["confidence_threshold"].isin([0.0, 0.20, 0.40, 0.60, 0.80])].to_string(index=False))


if __name__ == "__main__":
    run_benchmark()
