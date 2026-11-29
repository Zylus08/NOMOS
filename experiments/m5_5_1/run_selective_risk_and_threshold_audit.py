"""
NOMOS Milestone M5.5.1 — Phase 3 & 4: Selective Risk & Threshold Sensitivity Audit (Vectorized)
Evaluates fine-grained decision outcomes, Risk-Coverage Pareto frontier across confidence thresholds,
and executes Leave-One-System-Family-Out (LOFO) threshold sensitivity analysis.
"""

import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath("."))


def run_selective_risk_and_threshold_audit():
    print("=" * 75)
    print("NOMOS M5.5.1 Phase 3 & 4: Selective Risk, Coverage & Threshold Sensitivity Audit")
    print("=" * 75)

    df_conf = pd.read_csv("audit/m5_5/CONFIRMATORY_RESULTS.csv")
    df_m55 = df_conf[df_conf["condition"] == "M5_5_SelfDoubt"].copy()

    thresholds = [0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95]
    N_total = len(df_m55)  # 50 episodes (20 representable, 30 misspecified)

    # Compute confidence scores:
    conf_scores = []
    for _, row in df_m55.iterrows():
        if row["is_identified"]:
            err = row["weak_form_err"]
            conf = float(np.clip(1.0 - (err / 0.045), 0.05, 0.99))
        else:
            conf = 0.0
        conf_scores.append(conf)
    df_m55["confidence_score"] = conf_scores

    # Extract numpy arrays for fast vectorized computation
    is_ident_arr = df_m55["is_identified"].values.astype(bool)
    is_tier1_arr = df_m55["is_tier1"].values.astype(bool)
    conf_arr = df_m55["confidence_score"].values.astype(float)
    queries_arr = df_m55["queries_used"].values.astype(float)
    durations_arr = df_m55["duration_s"].values.astype(float)

    risk_coverage_records = []
    rng = np.random.RandomState(42)

    for tau in thresholds:
        accepted = is_ident_arr & (conf_arr >= tau)
        correct = accepted & is_tier1_arr
        incorrect = accepted & (~is_tier1_arr)
        abstained = ~accepted

        num_identified = int(np.sum(accepted))
        num_correct = int(np.sum(correct))
        num_incorrect = int(np.sum(incorrect))
        num_abstained = int(np.sum(abstained))

        cov = num_identified / N_total
        correct_cov = num_correct / N_total
        fci_rate = num_incorrect / N_total
        abst_rate = num_abstained / N_total
        sel_risk = (num_incorrect / num_identified) if num_identified > 0 else 0.0

        # Vectorized Bootstrap 95% CI on Selective Risk (B = 2000)
        boot_indices = rng.choice(N_total, size=(2000, N_total), replace=True)
        boot_accepted = accepted[boot_indices]
        boot_incorrect = incorrect[boot_indices]
        b_ident = np.sum(boot_accepted, axis=1)
        b_inc = np.sum(boot_incorrect, axis=1)
        with np.errstate(divide='ignore', invalid='ignore'):
            boot_risks = np.where(b_ident > 0, b_inc / b_ident, 0.0)
        risk_ci_low, risk_ci_high = np.percentile(boot_risks, [2.5, 97.5])

        risk_coverage_records.append({
            "confidence_threshold": tau,
            "coverage": round(cov, 4),
            "correct_coverage": round(correct_cov, 4),
            "selective_risk": round(sel_risk, 4),
            "risk_ci_low": round(risk_ci_low, 4),
            "risk_ci_high": round(risk_ci_high, 4),
            "false_ident_rate": round(fci_rate, 4),
            "abstention_rate": round(abst_rate, 4),
            "avg_queries_used": round(float(np.mean(queries_arr)), 2),
            "avg_compute_seconds": round(float(np.mean(durations_arr)), 4),
            "num_identified": num_identified,
            "num_correct": num_correct,
            "num_incorrect": num_incorrect,
            "num_total": N_total,
        })

    df_rc = pd.DataFrame(risk_coverage_records)
    out_rc_csv = "audit/m5_5_1/RISK_COVERAGE.csv"
    os.makedirs(os.path.dirname(out_rc_csv), exist_ok=True)
    df_rc.to_csv(out_rc_csv, index=False)
    print(f"Saved Risk-Coverage curves to {out_rc_csv}")
    print(df_rc[["confidence_threshold", "coverage", "correct_coverage", "selective_risk", "false_ident_rate", "abstention_rate"]])

    # 2. Leave-One-System-Family-Out (LOFO) Threshold Sensitivity
    systems = df_m55["system"].unique()
    lofo_records = []

    print("\n" + "=" * 75)
    print("LEAVE-ONE-SYSTEM-FAMILY-OUT (LOFO) SENSITIVITY AUDIT")
    print("=" * 75)

    for held_out_sys in systems:
        train_sub = df_m55[df_m55["system"] != held_out_sys]
        test_sub = df_m55[df_m55["system"] == held_out_sys]

        # Calibrate optimal weak_form threshold tau_weak on train_sub to maximize F1 of identification
        best_f1 = -1.0
        best_thresh = 0.04
        for cand_thresh in np.linspace(0.01, 0.10, 19):
            preds = train_sub["weak_form_err"] <= cand_thresh
            tp = int(((train_sub["is_tier1"] == True) & preds).sum())
            fp = int(((train_sub["is_tier1"] == False) & preds).sum())
            fn = int(((train_sub["is_tier1"] == True) & (~preds)).sum())
            f1 = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0
            if f1 > best_f1:
                best_f1 = f1
                best_thresh = cand_thresh

        # Evaluate calibrated threshold on untouched held-out system
        test_preds = test_sub["weak_form_err"] <= best_thresh
        test_tp = int(((test_sub["is_tier1"] == True) & test_preds).sum())
        test_fp = int(((test_sub["is_tier1"] == False) & test_preds).sum())
        test_fn = int(((test_sub["is_tier1"] == True) & (~test_preds)).sum())
        test_tn = int(((test_sub["is_tier1"] == False) & (~test_preds)).sum())
        test_acc = (test_tp + test_tn) / len(test_sub)
        test_fci = test_fp / len(test_sub)

        lofo_records.append({
            "held_out_system": held_out_sys,
            "calibrated_threshold": round(best_thresh, 4),
            "train_f1": round(best_f1, 4),
            "held_out_accuracy": round(test_acc, 4),
            "held_out_fci_rate": round(test_fci, 4),
            "test_n": len(test_sub),
        })
        print(f"Held out [{held_out_sys:18s}]: Calibrated Thresh={best_thresh:.4f}, "
              f"Held-out Accuracy={test_acc*100:.1f}%, Held-out FCI={test_fci*100:.1f}%")

    df_lofo = pd.DataFrame(lofo_records)
    out_lofo_csv = "audit/m5_5_1/LOFO_SENSITIVITY.csv"
    df_lofo.to_csv(out_lofo_csv, index=False)
    print(f"\nSaved LOFO sensitivity analysis to {out_lofo_csv}")


if __name__ == "__main__":
    run_selective_risk_and_threshold_audit()
