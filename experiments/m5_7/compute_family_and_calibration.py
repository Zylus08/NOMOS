import pandas as pd
import numpy as np
from scipy import stats

df_raw = pd.read_csv('audit/m5_7/SEALED_CONFIRMATORY_RESULTS.csv')
df_paired = pd.read_csv('audit/m5_7/PAIRED_COMPARISONS.csv')

print("=== 1. Family-by-Family Outcome Breakdown ===")
summary = df_raw.groupby(['family', 'condition', 'outcome']).size().unstack(fill_value=0)
print(summary)

print("\n=== 2. Leave-One-Family-Out (LOFO) Sensitivity for H1 ===")
families = df_paired['family'].unique()
lofo_results = []
for fam in families:
    sub = df_paired[df_paired['family'] != fam]
    b_bic_wcli = (sub['bic_outcome'] == 'WCLI').astype(int)
    b_act_wcli = (sub['active_outcome'] == 'WCLI').astype(int)
    
    b = int(np.sum((b_bic_wcli == 1) & (b_act_wcli == 0)))
    c = int(np.sum((b_bic_wcli == 0) & (b_act_wcli == 1)))
    n_disc = b + c
    p_val = stats.binomtest(b, n_disc, 0.5, alternative='two-sided').pvalue if n_disc > 0 else 1.0
    lofo_results.append({
        "excluded_family": fam,
        "n_episodes": len(sub),
        "discordant_b": b,
        "discordant_c": c,
        "p_mcnemar": p_val,
        "significant_alpha_01": p_val < 0.01,
    })

df_lofo = pd.DataFrame(lofo_results)
print(df_lofo.to_string(index=False))

print("\n=== 3. Confidence Calibration Metrics ===")
# Compute Brier score and ECE for Active Criticism and BIC_Only
for cond in ['BIC_ONLY', 'PASSIVE_ADEQUACY', 'ACTIVE_CRITICISM', 'SPACE_FILLING']:
    sub = df_raw[df_raw['condition'] == cond]
    conf = sub['confidence_score'].values
    y_true = (sub['outcome'] == 'CCLI').astype(int).values
    
    # Brier score
    brier = np.mean((conf - y_true) ** 2)
    
    # ECE (10 bins)
    bins = np.linspace(0.0, 1.0, 11)
    bin_indices = np.digitize(conf, bins) - 1
    ece = 0.0
    bin_details = []
    for i in range(10):
        in_bin = (bin_indices == i)
        if np.sum(in_bin) > 0:
            bin_conf = np.mean(conf[in_bin])
            bin_acc = np.mean(y_true[in_bin])
            bin_weight = np.sum(in_bin) / len(conf)
            ece += bin_weight * np.abs(bin_acc - bin_conf)
            bin_details.append((i, np.sum(in_bin), bin_conf, bin_acc))
            
    print(f"[{cond:18s}] Brier Score: {brier:.4f} | ECE: {ece:.4f}")
