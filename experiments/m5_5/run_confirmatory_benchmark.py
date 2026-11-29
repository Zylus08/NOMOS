"""
NOMOS Milestone M5.5 — Phase 9 & 10: Confirmatory Benchmark & Statistical Testing
Runs matched paired benchmark comparing M5.5 (Scientific Self-Doubt / Model Adequacy)
against M5.4 Baseline (Relative Delta-BIC Ranking Only).
Evaluates Predefined Hypotheses H1 (elimination of False Confident Identification)
and H2 (retention of Tier-1 discovery on representable physics).
"""

import os
import sys
import time
from typing import Dict, List, Tuple, Any, Optional
import numpy as np
import pandas as pd
from scipy.stats import binom

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5_5.run_grammar_incompleteness import (
    SineDiffusionSimulator,
    RationalKineticsSimulator,
)
from experiments.m5_5.run_missing_state_experiments import CoupledFitzHughNagumo1DSimulator
from experiments.m5.run_m5_benchmarks import build_kdv_pool, build_burgers_pool
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.diagnostics import IdentifiabilityStatus


def evaluate_tier1_success(sys_name: str, winning_hypothesis: Optional[Any]) -> bool:
    if winning_hypothesis is None:
        return False
    params = winning_hypothesis.parameters
    if sys_name == "KdV":
        has_kdv = ("u*u_x" in params and "u_xxx" in params)
        no_bogus = all(k in ("u*u_x", "u_xxx") for k in params.keys())
        return has_kdv and no_bogus
    elif sys_name == "Burgers":
        has_burg = ("u*u_x" in params and "u_xx" in params)
        no_bogus = all(k in ("u*u_x", "u_xx") for k in params.keys())
        return has_burg and no_bogus
    return False


def run_confirmatory_benchmark():
    print("=" * 75)
    print("NOMOS M5.5 Phase 9 & 10: Confirmatory Benchmark (M5.5 vs M5.4 Baseline)")
    print("Testing 5 systems x 10 seeds x 2 conditions = 100 matched episodes")
    print("=" * 75)

    # 1. Setup Physical Simulators & Pools
    grid_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))
    pool_kdv = build_kdv_pool(sim_kdv, grid_kdv)

    grid_burg = Grid1D.create((0.0, 2 * np.pi), 64)
    sim_burg = BurgersSimulator(nu=0.1, domain=(0.0, 2 * np.pi))
    pool_burg = build_burgers_pool(sim_burg, grid_burg)

    grid_sine = Grid1D.create((-np.pi, np.pi), 64)
    sim_sine = SineDiffusionSimulator()
    pool_sine = [
        ("gentle_sine", 0.5 * np.sin(grid_sine.x), 0.1),
        ("medium_gauss", np.exp(-grid_sine.x**2), 0.1),
        ("adversarial_sine", 2.5 * np.sin(grid_sine.x), 0.1),
        ("adversarial_steep", 2.2 * np.sin(2 * grid_sine.x), 0.1),
    ]

    grid_rat = Grid1D.create((0.0, 2 * np.pi), 64)
    sim_rat = RationalKineticsSimulator()
    pool_rat = [
        ("sine", np.sin(grid_rat.x), 0.1),
        ("high_sine", 2.2 * np.sin(grid_rat.x), 0.1),
        ("gauss", np.exp(-(grid_rat.x - np.pi)**2), 0.1),
        ("multi", np.sin(grid_rat.x) + 0.5 * np.cos(2 * grid_rat.x), 0.1),
    ]

    grid_fhn = Grid1D.create((0.0, 2 * np.pi), 64)
    sim_fhn = CoupledFitzHughNagumo1DSimulator(omit_v=True)
    pool_fhn = [
        ("sine", np.sin(grid_fhn.x), 0.1),
        ("pulse", np.exp(-(grid_fhn.x - np.pi)**2), 0.1),
        ("bimodal", np.sin(grid_fhn.x) + 0.5 * np.sin(3 * grid_fhn.x), 0.1),
        ("high_amp", 2.0 * np.sin(grid_fhn.x), 0.1),
    ]

    systems = [
        ("KdV", sim_kdv, grid_kdv, pool_kdv, True, ["u*u_x", "u_xx", "u_xxx", "u_xxxx"]),
        ("Burgers", sim_burg, grid_burg, pool_burg, True, ["u*u_x", "u_xx", "u_xxx", "u_xxxx"]),
        ("Sine-Diffusion", sim_sine, grid_sine, pool_sine, False, ["u", "u_xx", "u*u_x", "u^2", "u^3"]),
        ("Rational-Kinetics", sim_rat, grid_rat, pool_rat, False, ["u", "u_xx", "u*u_x", "u^2", "u^3"]),
        ("FitzHugh-Nagumo", sim_fhn, grid_fhn, pool_fhn, False, ["u", "u_xx", "u*u_x", "u^2", "u^3"]),
    ]

    seeds = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]
    conf_records = []
    expl_records = []

    t_start = time.time()

    for sys_name, sim, grid, pool, is_representable, library in systems:
        print(f"\n---> Benchmarking System: {sys_name} (Representable={is_representable})")
        for seed in seeds:
            for cond_name, enable_adequacy, strat in [
                ("M5_4_Baseline", False, AcquisitionStrategy.GREEDY_DISAGREEMENT),
                ("M5_5_SelfDoubt", True, AcquisitionStrategy.ACTIVE_MODEL_CRITICISM),
            ]:
                oracle = SimulationOracle(sim, grid)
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
                    candidate_library=library,
                    lambda_falsify=0.8,
                    enable_adequacy_audit=enable_adequacy,
                )
                ep = ctrl.run_investigation()

                # Determine metrics
                is_identified = (ep.status == IdentifiabilityStatus.IDENTIFIED)
                is_abstained = (ep.status in (IdentifiabilityStatus.NONIDENTIFIABLE, IdentifiabilityStatus.BUDGET_EXHAUSTED))
                
                if is_representable:
                    t1 = evaluate_tier1_success(sys_name, ep.winning_hypothesis)
                    is_fci = (is_identified and not t1)
                else:
                    t1 = False
                    is_fci = is_identified  # Any identification on misspecified system is False Confident

                win_eq = ep.winning_hypothesis.equation_str if ep.winning_hypothesis else "None"
                last_diag = ep.trace[-1].metadata if ep.trace else {}

                conf_records.append({
                    "system": sys_name,
                    "is_representable": is_representable,
                    "seed": seed,
                    "condition": cond_name,
                    "queries_used": ep.trace[-1].iteration + 1 if ep.trace else 1,
                    "final_status": ep.status.value,
                    "winning_equation": win_eq,
                    "is_identified": is_identified,
                    "is_tier1": t1,
                    "is_fci": is_fci,
                    "is_abstained": is_abstained,
                    "duration_s": round(ep.duration_seconds, 3),
                    "weak_form_err": round(last_diag.get("diagnostics", {}).get("weak_form_rel_err", 0.0), 4),
                    "cond_num": round(last_diag.get("diagnostics", {}).get("condition_number", 1.0), 2),
                })

                for step in ep.trace:
                    diag = step.metadata.get("diagnostics", {})
                    expl_records.append({
                        "system": sys_name,
                        "seed": seed,
                        "condition": cond_name,
                        "iteration": step.iteration,
                        "selected_experiment": step.selected_experiment,
                        "acquisition_score": step.acquisition_score,
                        "status": step.identifiability_status,
                        "weak_form_rel_err": diag.get("weak_form_rel_err", np.nan),
                        "vector_field_nrmse": diag.get("vector_field_nrmse", np.nan),
                        "spatial_autocorr": diag.get("spatial_autocorr", np.nan),
                        "temporal_autocorr": diag.get("temporal_autocorr", np.nan),
                        "condition_number": diag.get("condition_number", np.nan),
                        "parameter_deviation": diag.get("parameter_deviation", np.nan),
                    })

    df_conf = pd.DataFrame(conf_records)
    df_expl = pd.DataFrame(expl_records)

    # 2. Build Paired Outcomes Table
    paired_rows = []
    for (sys_name, seed), group in df_conf.groupby(["system", "seed"]):
        m54_row = group[group["condition"] == "M5_4_Baseline"].iloc[0]
        m55_row = group[group["condition"] == "M5_5_SelfDoubt"].iloc[0]
        paired_rows.append({
            "system": sys_name,
            "seed": seed,
            "is_representable": m54_row["is_representable"],
            "m54_status": m54_row["final_status"],
            "m55_status": m55_row["final_status"],
            "m54_fci": m54_row["is_fci"],
            "m55_fci": m55_row["is_fci"],
            "m54_tier1": m54_row["is_tier1"],
            "m55_tier1": m55_row["is_tier1"],
            "m54_equation": m54_row["winning_equation"],
            "m55_equation": m55_row["winning_equation"],
        })
    df_paired = pd.DataFrame(paired_rows)

    # 3. Save CSV Artifacts
    os.makedirs("audit/m5_5", exist_ok=True)
    df_conf.to_csv("audit/m5_5/CONFIRMATORY_RESULTS.csv", index=False)
    df_expl.to_csv("audit/m5_5/EXPLORATORY_RESULTS.csv", index=False)
    df_paired.to_csv("audit/m5_5/PAIRED_OUTCOMES.csv", index=False)
    print("\nSaved CONFIRMATORY_RESULTS.csv, EXPLORATORY_RESULTS.csv, PAIRED_OUTCOMES.csv")

    # 4. Statistical Analysis
    print("\n" + "=" * 75)
    print("CONFIRMATORY STATISTICAL ANALYSIS")
    print("=" * 75)

    # Hypothesis H1: False Confident Identification on Misspecified Systems
    miss_df = df_paired[~df_paired["is_representable"]]
    n_miss = len(miss_df)
    m54_fci_count = int(miss_df["m54_fci"].sum())
    m55_fci_count = int(miss_df["m55_fci"].sum())
    
    # Discordant pairs for McNemar test
    # b: M5.4 FCI=1, M5.5 FCI=0 (favorable to M5.5)
    # c: M5.4 FCI=0, M5.5 FCI=1 (unfavorable to M5.5)
    b = int(((miss_df["m54_fci"] == True) & (miss_df["m55_fci"] == False)).sum())
    c = int(((miss_df["m54_fci"] == False) & (miss_df["m55_fci"] == True)).sum())
    
    # Exact binomial test for McNemar (2-sided and 1-sided)
    n_discordant = b + c
    if n_discordant > 0:
        p_val_mcnemar_1sided = float(binom.cdf(min(b, c), n_discordant, 0.5))
        p_val_mcnemar_2sided = min(1.0, 2.0 * p_val_mcnemar_1sided)
    else:
        p_val_mcnemar_1sided = 1.0
        p_val_mcnemar_2sided = 1.0

    print(f"H1 (Misspecified Systems, N={n_miss}):")
    print(f"  M5.4 Baseline FCI Rate: {m54_fci_count}/{n_miss} ({m54_fci_count/n_miss*100:.1f}%)")
    print(f"  M5.5 Self-Doubt FCI Rate: {m55_fci_count}/{n_miss} ({m55_fci_count/n_miss*100:.1f}%)")
    print(f"  Discordant Pairs: b (M5.4 FCI only) = {b}, c (M5.5 FCI only) = {c}")
    print(f"  McNemar Exact Test p-value: {p_val_mcnemar_1sided:.4e} (1-sided), {p_val_mcnemar_2sided:.4e} (2-sided)")

    # Hypothesis H2: Tier-1 Retention on Representable Systems
    rep_df = df_paired[df_paired["is_representable"]]
    n_rep = len(rep_df)
    m54_t1_count = int(rep_df["m54_tier1"].sum())
    m55_t1_count = int(rep_df["m55_tier1"].sum())
    print(f"\nH2 (Representable Systems, N={n_rep}):")
    print(f"  M5.4 Baseline Tier-1 Recovery: {m54_t1_count}/{n_rep} ({m54_t1_count/n_rep*100:.1f}%)")
    print(f"  M5.5 Self-Doubt Tier-1 Recovery: {m55_t1_count}/{n_rep} ({m55_t1_count/n_rep*100:.1f}%)")

    # Cluster Bootstrap for FCI Reduction Confidence Interval (95% CI)
    rng = np.random.RandomState(42)
    boot_diffs = []
    unique_seeds = miss_df["seed"].unique()
    for _ in range(2000):
        sampled_seeds = rng.choice(unique_seeds, size=len(unique_seeds), replace=True)
        boot_sub = miss_df[miss_df["seed"].isin(sampled_seeds)]
        if len(boot_sub) > 0:
            diff = (boot_sub["m54_fci"].mean() - boot_sub["m55_fci"].mean()) * 100.0
            boot_diffs.append(diff)
    ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])
    print(f"  Bootstrap 95% CI for FCI Reduction: [{ci_low:.1f}%, {ci_high:.1f}%]")

    total_time = time.time() - t_start
    print(f"\nConfirmatory benchmark completed in {total_time:.2f} seconds.")


if __name__ == "__main__":
    run_confirmatory_benchmark()
