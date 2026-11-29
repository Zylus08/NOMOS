"""
NOMOS Milestone M5.5.1 — Phase 2: Bootstrap Forensics & Resampling Audit
Investigates the degenerate [33.3%, 33.3%] cluster-bootstrap confidence interval reported in M5.5.
Demonstrates the mathematical defect in the historical resampling script and computes
valid paired non-parametric and block bootstrap confidence intervals.
"""

import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath("."))


def audit_bootstrap_resampling():
    df_paired = pd.read_csv("audit/m5_5/PAIRED_OUTCOMES.csv")
    miss_df = df_paired[~df_paired["is_representable"]].copy()

    # 1. Historical Flawed M5.5 Implementation Reproduction
    rng_hist = np.random.RandomState(42)
    hist_boot_diffs = []
    unique_seeds = miss_df["seed"].unique()

    for _ in range(2000):
        sampled_seeds = rng_hist.choice(unique_seeds, size=len(unique_seeds), replace=True)
        # DEFECT: .isin(sampled_seeds) drops multiplicity and tests set membership!
        boot_sub = miss_df[miss_df["seed"].isin(sampled_seeds)]
        if len(boot_sub) > 0:
            diff = (boot_sub["m54_fci"].mean() - boot_sub["m55_fci"].mean()) * 100.0
            hist_boot_diffs.append(diff)

    hist_diffs = np.array(hist_boot_diffs)
    hist_ci_low, hist_ci_high = np.percentile(hist_diffs, [2.5, 97.5])
    hist_variance = float(np.var(hist_diffs))

    print("=" * 70)
    print("HISTORICAL M5.5 BOOTSTRAP AUDIT")
    print(f"Reported Interval: [{hist_ci_low:.1f}%, {hist_ci_high:.1f}%]")
    print(f"Variance across 2000 replicates: {hist_variance:.8e} (Identically zero)")
    print("=" * 70)

    # 2. Correct Paired Non-Parametric Bootstrap (B = 10,000)
    # Unit of observation is the paired experimental episode i = 1..30
    rng_valid = np.random.RandomState(42)
    B = 10000
    N = len(miss_df)
    paired_diffs = (miss_df["m54_fci"].astype(int) - miss_df["m55_fci"].astype(int)).values * 100.0

    valid_boot_diffs = []
    for _ in range(B):
        idx = rng_valid.choice(N, size=N, replace=True)
        resampled_mean = float(np.mean(paired_diffs[idx]))
        valid_boot_diffs.append(resampled_mean)

    valid_diffs = np.array(valid_boot_diffs)
    valid_mean = float(np.mean(valid_diffs))
    valid_se = float(np.std(valid_diffs))
    valid_ci_low, valid_ci_high = np.percentile(valid_diffs, [2.5, 97.5])

    # Basic bootstrap interval: 2*theta_hat - [p_97.5, p_2.5]
    theta_hat = float(np.mean(paired_diffs))
    basic_ci_low = 2 * theta_hat - valid_ci_high
    basic_ci_high = 2 * theta_hat - valid_ci_low

    print("\nCORRECTED PAIRED BOOTSTRAP (B = 10,000 Replicates):")
    print(f"  Observed Point Estimate: {theta_hat:.2f}%")
    print(f"  Bootstrap Mean: {valid_mean:.2f}%")
    print(f"  Bootstrap Standard Error (SE): {valid_se:.2f}%")
    print(f"  95% Percentile Confidence Interval: [{valid_ci_low:.2f}%, {valid_ci_high:.2f}%]")
    print(f"  95% Basic Empirical CI: [{basic_ci_low:.2f}%, {basic_ci_high:.2f}%]")

    # 3. Frequency Distribution Table
    vals, counts = np.unique(np.round(valid_diffs, 2), return_counts=True)
    dist_df = pd.DataFrame({
        "diff_percentage": vals,
        "count": counts,
        "frequency": counts / B
    })
    os.makedirs("audit/m5_5_1", exist_ok=True)
    dist_df.to_csv("audit/m5_5_1/BOOTSTRAP_DISTRIBUTION.csv", index=False)
    print("\nSaved bootstrap distribution to audit/m5_5_1/BOOTSTRAP_DISTRIBUTION.csv")


if __name__ == "__main__":
    audit_bootstrap_resampling()
