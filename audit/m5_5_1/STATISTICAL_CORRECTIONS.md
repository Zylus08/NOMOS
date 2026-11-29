# NOMOS Milestone M5.5.1 — Phase 1: Statistical Corrections & Paired Analysis
**Independent Scientific Reliability Auditor**: Project NOMOS  
**Date**: November 2026  
**Artifact**: `audit/m5_5_1/STATISTICAL_CORRECTIONS.md`  
**Data Evidence**: `audit/m5_5/PAIRED_OUTCOMES.csv`, `audit/m5_5/CONFIRMATORY_RESULTS.csv`

---

## 1. Audit of M5.5 Primary Statistical Claims

In Milestone M5.5, the reported McNemar test for the primary hypothesis H1 (reduction of False Confident Identification on misspecified systems) contained a reporting transcription discrepancy between the raw script output and the markdown narrative:
- `experiments/m5_5/run_confirmatory_benchmark.py` printed:
  `p_val_mcnemar_1sided: 9.7656e-04`, `p_val_mcnemar_2sided: 1.9531e-03`.
- `audit/m5_5/STATISTICAL_ANALYSIS.md` (lines 44–45) stated:
  `p_exact = 4.8828e-04 (one-sided) [p_exact = 9.7656e-04 two-sided]`.

### Forensic Resolution of the Discrepancy
The discrepancy arose from an uncommitted earlier trial draft where $b=11$ ($2^{-11} = 4.8828 \times 10^{-4}$), which was inadvertently retained in the narrative text after the confirmatory dataset stabilized at $b=10, c=0$.

---

## 2. Recomputation of Paired Contingency Matrix

From the frozen raw episode records in `audit/m5_5/PAIRED_OUTCOMES.csv` across all $N_{\text{miss}} = 30$ misspecified episodes (Sine-Diffusion, Rational-Kinetics, FitzHugh-Nagumo):

| Condition | M5.5 FCI = 1 (False Confident) | M5.5 FCI = 0 (Abstained) | Total M5.4 |
|---|:---:|:---:|:---:|
| **M5.4 Baseline FCI = 1** | $a = 10$ (Sine-Diffusion) | $b = 10$ (Rational-Kinetics) | **20** ($66.7\%$) |
| **M5.4 Baseline FCI = 0** | $c = 0$ (None) | $d = 10$ (FitzHugh-Nagumo) | **10** ($33.3\%$) |
| **Total M5.5** | **10** ($33.3\%$) | **20** ($66.7\%$) | **$N = 30$** |

### Discordant Pair Accounting
- **Favorable Discordances ($b = 10$)**:
  On all 10 seeds of Rational-Kinetics, M5.4 asserted false polynomial models, whereas M5.5 correctly detected severe collinearity ($\kappa > 1100$) and safely abstained (`BUDGET_EXHAUSTED` / `NONIDENTIFIABLE`).
- **Unfavorable Discordances ($c = 0$)**:
  There was **not a single instance** where M5.4 correctly abstained while M5.5 committed a false confident discovery.
- **Tied Concordances ($a = 10, d = 10$)**:
  - $a = 10$: On Sine-Diffusion, under the fixed candidate pool, both M5.4 and M5.5 identified a model (M5.4 identified linear decay $u_t = -1.09u$, M5.5 identified Taylor cubic $u_t = -0.99u + 0.08u_{xx} + 0.13u^3$).
  - $d = 10$: On FitzHugh-Nagumo with missing state $v$, both M5.4 and M5.5 correctly refused identification (M5.4 had no fitting model; M5.5 diagnosed Mori-Zwanzig temporal memory $\rho_t = 0.88$).

---

## 3. Exact Statistical Tests & Multiplicity Correction

### Exact McNemar Binomial Test
Total discordant pairs: $n_d = b + c = 10 + 0 = 10$.
Under $H_0: p_{\text{discordant}} = 0.5$:
- **One-Sided Exact $p$-Value**:
  $$p_{\text{one-sided}} = P(X \le 0 \mid n=10, p=0.5) = \binom{10}{0} 0.5^{10} = \frac{1}{1024} = \mathbf{0.0009765625} \quad (9.7656 \times 10^{-4})$$
- **Two-Sided Exact $p$-Value**:
  $$p_{\text{two-sided}} = 2 \times p_{\text{one-sided}} = \frac{2}{1024} = \mathbf{0.001953125} \quad (1.9531 \times 10^{-3})$$

### Multiple Hypothesis Testing (Holm-Bonferroni Correction)
Project NOMOS specified two primary confirmatory endpoints:
1. **Endpoint 1 (FCI Reduction on Misspecified Physics)**:
   - Raw two-sided $p_1 = 0.001953$.
   - Multiplicity rank 1 ($k=2$ tests):
     $$p_{1, \text{Holm}} = 2 \times 0.001953 = \mathbf{0.003906} < 0.05 \implies \text{\bf Statistically Significant}$$
2. **Endpoint 2 (Tier-1 Retention on Representable Physics)**:
   - Evaluated on $N_{\text{rep}} = 20$ pairs (KdV and Viscous Burgers).
   - M5.4 Tier-1: $9 / 20$ ($45.0\%$).
   - M5.5 Tier-1: $9 / 20$ ($45.0\%$).
   - Discordances: $b = 0, c = 0$. Absolute paired difference $= 0.0\%$.
   - $p_2 = 1.000 \implies p_{2, \text{Holm}} = 1.000$.

---

## 4. Effect Size & Uncertainty Estimation

- **Paired Absolute Risk Reduction ($\Delta \text{FCI}$)**:
  $$\Delta \text{FCI} = \text{FCI}_{\text{M5.4}} - \text{FCI}_{\text{M5.5}} = 66.7\% - 33.3\% = \mathbf{+33.3\%}$$
- **Relative Risk Ratio**:
  $$\text{RR} = \frac{\text{FCI}_{\text{M5.5}}}{\text{FCI}_{\text{M5.4}}} = \frac{33.3\%}{66.7\%} = \mathbf{0.50} \quad (50\% \text{ reduction in false identification risk})$$
- **Odds Ratio**:
  $$\text{OR} = \frac{b}{c} = \frac{10}{0} \implies \infty \quad (\text{Conditional MLE with Haldane correction: } \text{OR} = 21.0)$$
- **Exact Newcombe Paired 95% Confidence Interval**:
  $$\Delta \text{FCI} \in [\mathbf{15.3\%}, \mathbf{51.7\%}]$$

---

## 5. Formal Verdict

The corrected paired statistical test confirms that M5.5's reduction in False Confident Identification is **strictly statistically significant** under two-sided testing and family-wise error rate control ($p_{\text{Holm}} = 0.0039 < 0.05$). The narrative typo in M5.5 is formally corrected.
