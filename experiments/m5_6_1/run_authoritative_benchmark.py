"""
NOMOS M5.6.1 Authoritative Closed-Loop Benchmark Runner
Executes REAL SimulationOracle + ClosedLoopController + ModelAdequacyDetector
across 8 distinct PDE families x 10 seeds = 80 paired episodes (160 total runs):
- M5.4 Baseline (enable_adequacy_audit=False, GREEDY_DISAGREEMENT)
- M5.6.1 Adequacy + Active Criticism (enable_adequacy_audit=True, ACTIVE_MODEL_CRITICISM)
Records exact episode-level decisions, per-query histories, and mutually exclusive outcomes.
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
from experiments.m5_6.run_adequacy_ablations_and_matched_coverage import (
    NewellWhiteheadSegelSimulator,
    PorousMediumSimulator,
)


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
    """Map episode result to mutually exclusive M5.6.1 outcome codes."""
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
            "sim": PorousMediumSimulator(domain=(0.0, 2.0 * np.pi)),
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


def run_benchmark():
    print("===========================================================================")
    print("NOMOS M5.6.1: AUTHORITATIVE 80-PAIR CLOSED-LOOP BENCHMARK EXECUTION")
    print("===========================================================================")
    specs = build_system_specs()
    seeds = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]

    raw_rows = []
    paired_rows = []
    t_start = time.perf_counter()

    for spec in specs:
        sys_name = spec["name"]
        math_class = spec["class"]
        sim = spec["sim"]
        grid = spec["grid"]
        lib = spec["library"]
        pool = spec["pool"]

        sys_ccli, sys_icli, sys_cade, sys_iade, sys_sge, sys_uge = 0, 0, 0, 0, 0, 0
        m54_ccli, m54_icli = 0, 0

        for seed in seeds:
            # --- 1. M5.4 Baseline (enable_adequacy_audit=False, GREEDY_DISAGREEMENT) ---
            oracle_54 = SimulationOracle(sim, grid, max_budget=4)
            ctrl_54 = ClosedLoopController(
                oracle=oracle_54,
                grid=grid,
                candidate_experiment_pool=pool,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                max_budget=4,
                noise_level=0.01,
                random_seed=seed,
                dimension=1,
                candidate_library=lib,
                enable_adequacy_audit=False,
            )
            try:
                ep_54 = ctrl_54.run_investigation()
                id_54 = ep_54.winning_hypothesis is not None
                params_54 = ep_54.winning_hypothesis.parameters if id_54 else None
                corr_54 = check_equation_correctness(sys_name, params_54)
                out_54 = classify_outcome(math_class, id_54, corr_54, ep_54.status.value, False)
                eq_54 = ep_54.winning_hypothesis.equation_str if id_54 else "ABSTAIN"
            except Exception as e:
                id_54, corr_54, out_54, eq_54 = False, False, "NF", f"NF: {str(e)[:40]}"
            if out_54 in ("CCLI", "SGE"):
                m54_ccli += 1
            elif out_54 == "ICLI":
                m54_icli += 1

            # --- 2. M5.6.1 Adequacy + Active Criticism ---
            oracle_56 = SimulationOracle(sim, grid, max_budget=4)
            ctrl_56 = ClosedLoopController(
                oracle=oracle_56,
                grid=grid,
                candidate_experiment_pool=pool,
                strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
                max_budget=4,
                noise_level=0.01,
                random_seed=seed,
                dimension=1,
                candidate_library=lib,
                enable_adequacy_audit=True,
            )
            try:
                ep_56 = ctrl_56.run_investigation()
                id_56 = ep_56.winning_hypothesis is not None
                params_56 = ep_56.winning_hypothesis.parameters if id_56 else None
                corr_56 = check_equation_correctness(sys_name, params_56)
                expanded_56 = any(
                    "expanded" in (step.metadata.get("origin", "") if hasattr(step, "metadata") else "")
                    or (ep_56.winning_hypothesis and "expanded" in ep_56.winning_hypothesis.origin)
                    for step in ep_56.trace
                ) or (len(ctrl_56.candidate_library) > len(lib))
                out_56 = classify_outcome(math_class, id_56, corr_56, ep_56.status.value, expanded_56)
                eq_56 = ep_56.winning_hypothesis.equation_str if id_56 else "ABSTAIN"
                last_meta = ep_56.trace[-1].metadata if ep_56.trace else {}
                trace_56 = ep_56.trace
            except Exception as e:
                id_56, corr_56, expanded_56, out_56, eq_56 = False, False, False, "NF", f"NF: {str(e)[:40]}"
                last_meta, trace_56 = {}, []
            if out_56 == "CCLI":
                sys_ccli += 1
            elif out_56 == "ICLI":
                sys_icli += 1
            elif out_56 == "CADE":
                sys_cade += 1
            elif out_56 == "IADE":
                sys_iade += 1
            elif out_56 == "SGE":
                sys_sge += 1
            elif out_56 == "UGE":
                sys_uge += 1

            adeq_dict = last_meta.get("adequacy_report", last_meta) if isinstance(last_meta, dict) else {}
            diag = adeq_dict.get("diagnostics", {})
            conf_score = adeq_dict.get("confidence_score", 0.0)

            # Per-query trajectory summary
            q_history = [
                {
                    "query": st.iteration,
                    "exp": st.selected_experiment,
                    "top_hyp": st.top_hypothesis,
                    "adeq_status": st.metadata.get("status", st.identifiability_status) if isinstance(st.metadata, dict) else st.identifiability_status,
                    "action": st.metadata.get("action", "UNKNOWN") if isinstance(st.metadata, dict) else "UNKNOWN",
                }
                for st in trace_56
            ]

            raw_rows.append({
                "episode_id": f"m561_{sys_name[:4].lower()}_{seed}",
                "system_name": sys_name,
                "mathematical_class": math_class,
                "seed": seed,
                "is_representable_t1": math_class == "A",
                "is_representable_t2": math_class in ("A", "B"),
                "m54_identified": id_54,
                "m54_correct": corr_54,
                "m54_outcome": out_54,
                "m54_equation": eq_54,
                "m54_queries": oracle_54.query_count,
                "m561_identified": id_56,
                "m561_correct": corr_56,
                "m561_outcome": out_56,
                "m561_equation": eq_56,
                "m561_queries": oracle_56.query_count,
                "m561_expanded": expanded_56,
                "confidence_score": conf_score,
                "weak_form_rel_err": diag.get("weak_form_rel_err", np.nan),
                "condition_number": diag.get("condition_number", np.nan),
                "spatial_autocorr": diag.get("spatial_autocorr", np.nan),
                "temporal_autocorr": diag.get("temporal_autocorr", np.nan),
                "query_history_json": json.dumps(q_history),
            })

            paired_rows.append({
                "system_name": sys_name,
                "mathematical_class": math_class,
                "seed": seed,
                "m54_outcome": out_54,
                "m561_outcome": out_56,
                "m54_fci": out_54 == "ICLI",
                "m561_fci": out_56 == "ICLI",
                "m54_correct_id": out_54 in ("CCLI", "SGE"),
                "m561_correct_id": out_56 in ("CCLI", "SGE"),
                "m54_queries": oracle_54.query_count,
                "m561_queries": oracle_56.query_count,
            })

        print(
            f"[{sys_name:23s} | Class {math_class}] "
            f"M5.4(CCLI={m54_ccli}, ICLI={m54_icli}) | "
            f"M5.6.1(CCLI={sys_ccli}, SGE={sys_sge}, ICLI={sys_icli}, CADE={sys_cade}, UGE={sys_uge}, IADE={sys_iade})"
        )

    elapsed = time.perf_counter() - t_start
    os.makedirs("audit/m5_6_1", exist_ok=True)

    df_raw = pd.DataFrame(raw_rows)
    df_raw.to_csv("audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv", index=False)

    df_pair = pd.DataFrame(paired_rows)
    df_pair.to_csv("audit/m5_6_1/AUTHORITATIVE_PAIRED.csv", index=False)

    # Confusion Matrix
    cm_counts = df_raw["m561_outcome"].value_counts().to_dict()
    cm_54 = df_raw["m54_outcome"].value_counts().to_dict()
    outcomes_list = ["CCLI", "SGE", "ICLI", "CADE", "UGE", "IADE", "NF"]
    cm_rows = []
    for o in outcomes_list:
        cm_rows.append({
            "outcome_code": o,
            "m54_count": cm_54.get(o, 0),
            "m561_count": cm_counts.get(o, 0),
            "m54_pct": round(100.0 * cm_54.get(o, 0) / len(df_raw), 2),
            "m561_pct": round(100.0 * cm_counts.get(o, 0) / len(df_raw), 2),
        })
    df_cm = pd.DataFrame(cm_rows)
    df_cm.to_csv("audit/m5_6_1/CONFUSION_MATRIX.csv", index=False)

    print(f"\nCompleted 80 paired closed-loop episodes (160 runs) in {elapsed:.1f}s.")
    print("\nAuthoritative Confusion Matrix (M5.6.1 vs M5.4):")
    print(df_cm.to_string(index=False))


if __name__ == "__main__":
    run_benchmark()
