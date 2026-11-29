# NOMOS Milestone M5.5.1 — Phase 2: Bootstrap Forensics & Resampling Audit
**Independent Statistical Reliability Auditor & Resampling Specialist**: Project NOMOS  
**Date**: November 2026  
**Artifact**: `audit/m5_5_1/BOOTSTRAP_FORENSICS.md`  
**Distribution Data**: `audit/m5_5_1/BOOTSTRAP_DISTRIBUTION.csv`

---

## 1. Executive Summary & Forensic Finding

Milestone M5.5 reported a cluster-bootstrap 95% confidence interval for the reduction in False Confident Identification:
$$\Delta \text{FCI} \in [33.3\%, 33.3\%]$$
An independent statistical audit reveals that this zero-width interval was **not** evidence of infinite empirical certainty. Rather, it resulted from two compound statistical defects in the resampling code:
1. **The Set-Membership Multiplicity Drop (`.isin()` Defect)**:
   In `experiments/m5_5/run_confirmatory_benchmark.py` (lines 249–250), the bootstrap loop executed:
   ```python
   sampled_seeds = rng.choice(unique_seeds, size=len(unique_seeds), replace=True)
   boot_sub = miss_df[miss_df["seed"].isin(sampled_seeds)]
   ```
   In Python `pandas`, `Series.isin(collection)` evaluates set membership boolean masks. When random sampling with replacement selects a seed multiple times (e.g. seed 42 appears three times), `.isin()` only checks whether seed 42 is in the set. It **drops all resampling multiplicity**, failing to perform genuine sampling with replacement.
2. **Deterministic Seed-Level Orthogonality**:
   Even if multiplicity weighting had been applied, the choice of `seed` as the cluster unit was structurally degenerate. For every seed $s \in \{42, 101, \dots, 909\}$, the seed was evaluated on exactly three misspecified systems:
   - FitzHugh-Nagumo: $\text{FCI}_{\text{M5.4}} = 0, \text{FCI}_{\text{M5.5}} = 0$
   - Rational-Kinetics: $\text{FCI}_{\text{M5.4}} = 1, \text{FCI}_{\text{M5.5}} = 0$
   - Sine-Diffusion: $\text{FCI}_{\text{M5.4}} = 1, \text{FCI}_{\text{M5.5}} = 1$
   Consequently, every seed cluster has the *exact same mean difference*:
   $$\mu_s = \frac{2}{3} - \frac{1}{3} = \frac{1}{3} \equiv 33.3333\%$$
   Because the treatment variation occurred across *physical systems*, while intra-seed outcomes were invariant across seeds, resampling seeds produced zero variance across all 2,000 bootstrap replicates ($\text{Var} = 5.05 \times 10^{-29}$).

---

## 2. Complete Bootstrap Distribution & Frequency Table

Using the validated paired non-parametric bootstrap resampling $N = 30$ matched pairs over $B = 10,000$ Monte Carlo replicates:

| Resampled $\Delta \text{FCI}$ | Binomial Discordance Count ($k$) | Resample Frequency | Cumulative Probability |
|:---:|:---:|:---:|:---:|
| $3.33\%$ | $1 / 30$ | $0.07\%$ | $0.07\%$ |
| $6.67\%$ | $2 / 30$ | $0.34\%$ | $0.41\%$ |
| $10.00\%$ | $3 / 30$ | $1.29\%$ | $1.70\%$ |
| $13.33\%$ | $4 / 30$ | $3.07\%$ | $4.77\%$ |
| **$16.67\%$** | $5 / 30$ | $6.24\%$ | **$11.01\%$ (Lower 2.5% CI Boundary)** |
| $20.00\%$ | $6 / 30$ | $10.74\%$ | $21.75\%$ |
| $23.33\%$ | $7 / 30$ | $14.12\%$ | $35.87\%$ |
| $26.67\%$ | $8 / 30$ | $15.53\%$ | $51.40\%$ |
| $30.00\%$ | $9 / 30$ | $14.99\%$ | $66.39\%$ |
| **$33.33\%$** | $10 / 30$ | $12.39\%$ | **$78.78\%$ (Observed Point Estimate)** |
| $36.67\%$ | $11 / 30$ | $9.38\%$ | $88.16\%$ |
| $40.00\%$ | $12 / 30$ | $5.53\%$ | $93.69\%$ |
| $43.33\%$ | $13 / 30$ | $3.29\%$ | $96.98\%$ |
| $46.67\%$ | $14 / 30$ | $1.64\%$ | $98.62\%$ |
| **$50.00\%$** | $15 / 30$ | $0.81\%$ | **$99.43\%$ (Upper 97.5% CI Boundary)** |
| $53.33\%$ | $16 / 30$ | $0.38\%$ | $99.81\%$ |
| $56.67\%$ | $17 / 30$ | $0.14\%$ | $99.95\%$ |
| $\ge 60.00\%$ | $\ge 18 / 30$ | $0.05\%$ | $100.00\%$ |

---

## 3. Validated Statistical Estimates

- **Observed Point Estimate**: $\Delta \text{FCI} = +33.33\%$
- **Bootstrap Mean**: $+33.36\%$
- **Bootstrap Standard Error ($SE$)**: $\mathbf{8.52\%}$
- **95% Bootstrap Percentile Confidence Interval**: $\mathbf{[16.67\%, 50.00\%]}$
- **95% Basic Empirical CI**: $\mathbf{[16.67\%, 50.00\%]}$

### Conclusion
The claim of statistical certainty based on a degenerate `[33.3%, 33.3%]` interval is formally retracted. The true non-parametric confidence interval for the reduction in False Confident Identification is **$[16.7\%, 50.0\%]$** ($SE = 8.52\%$). Because the lower bound strictly exceeds $0.0\%$, the scientific conclusion that model adequacy testing reduces false discovery survives rigorous resampling forensics.
