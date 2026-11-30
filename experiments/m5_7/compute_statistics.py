import pandas as pd
import numpy as np
from scipy import stats

df_paired = pd.read_csv('audit/m5_7/PAIRED_COMPARISONS.csv')

# H1: McNemar test comparing WCLI between BIC_ONLY and ACTIVE_CRITICISM
b_bic_wcli = (df_paired['bic_outcome'] == 'WCLI').astype(int)
b_act_wcli = (df_paired['active_outcome'] == 'WCLI').astype(int)

table_wcli = pd.crosstab(b_bic_wcli, b_act_wcli)
print('=== Paired WCLI Contingency Table (Rows: BIC_ONLY, Cols: ACTIVE_CRITICISM) ===')
print(table_wcli)

b = int(np.sum((b_bic_wcli == 1) & (b_act_wcli == 0)))
c = int(np.sum((b_bic_wcli == 0) & (b_act_wcli == 1)))
n_discordant = b + c

p_mcnemar = stats.binomtest(b, n_discordant, 0.5, alternative='two-sided').pvalue
print(f'\nDiscordant pairs: b={b} (BIC wrong, Active safe), c={c} (BIC safe, Active wrong)')
print(f'Exact two-sided McNemar p-value: {p_mcnemar:.10e}')

# Bootstrap 95% Confidence Interval for Difference in FCI (BIC - Active)
rng = np.random.default_rng(42)
n_episodes = len(df_paired)
diffs = []
for _ in range(10000):
    idx = rng.choice(n_episodes, size=n_episodes, replace=True)
    fci_bic = np.mean(b_bic_wcli.iloc[idx])
    fci_act = np.mean(b_act_wcli.iloc[idx])
    diffs.append(fci_bic - fci_act)

ci_low, ci_high = np.percentile(diffs, [2.5, 97.5])
print(f'Bootstrap 95% CI for FCI reduction (BIC - Active): [{ci_low*100:.2f}%, {ci_high*100:.2f}%]')

# H2: Query efficiency
df_raw = pd.read_csv('audit/m5_7/SEALED_CONFIRMATORY_RESULTS.csv')
act_ccli = df_raw[(df_raw['condition'] == 'ACTIVE_CRITICISM') & (df_raw['outcome'] == 'CCLI')]
spc_ccli = df_raw[(df_raw['condition'] == 'SPACE_FILLING') & (df_raw['outcome'] == 'CCLI')]
pas_ccli = df_raw[(df_raw['condition'] == 'PASSIVE_ADEQUACY') & (df_raw['outcome'] == 'CCLI')]

print(f'\nActive CCLI queries (mean={act_ccli["queries_used"].mean():.2f}):', list(act_ccli['queries_used']))
print(f'Space-filling CCLI queries (mean={spc_ccli["queries_used"].mean():.2f}):', list(spc_ccli['queries_used']))
print(f'Passive CCLI queries (mean={pas_ccli["queries_used"].mean():.2f}):', list(pas_ccli['queries_used']))

# Paired query test across Class A episodes
paired_a = df_paired[df_paired['math_class'] == 'A']
diff_q = paired_a['space_queries'] - paired_a['active_queries']
non_zero = diff_q[diff_q != 0]
if len(non_zero) > 0:
    w_stat, w_pval = stats.wilcoxon(non_zero, alternative='greater')
    print(f'\nWilcoxon test (Space-filling queries > Active queries on Class A): W={w_stat}, p={w_pval:.4f}')
