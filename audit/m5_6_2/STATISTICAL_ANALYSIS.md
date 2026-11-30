# Project NOMOS — Milestone M5.6.2 Reconciled Statistical Analysis
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Data Sources:** `audit/m5_6_2/AUTHORITATIVE_DECISIONS.csv`, `PAIRED_OUTCOMES.csv`, `ATTRIBUTION_COMPARISON.csv`  

---

## 1. Denominator Reconciliation and Population Structure
All metrics in Milestone M5.6.2 are evaluated on the complete, non-truncated benchmark population:
- **Total Episodes:** $N = 80$ (8 physical PDE families $\times$ 10 random seeds)
- **Representable Class A Systems:** 30 episodes (Korteweg-de Vries, Viscous Burgers, Newell-Whitehead-Segel)
- **Grammar-Expandable Class B Systems:** 20 episodes (Sine-Gordon Diffusion, Rational-Kinetics)
- **Unrepresentable Class C Systems:** 30 episodes (Exponential Combustion, Porous Medium Diffusion, Coupled FitzHugh-Nagumo)
- **Valid Numerical Executions:** **80 / 80 (100.0%)** (zero numerical failures after Porous Medium solver stabilization).

---

## 2. Statistical Outcomes Comparison

| Outcome Code | Meaning | M5.4 Baseline | Passive Adequacy | Active Model Criticism |
| :---: | :--- | :---: | :---: | :---: |
| **CCLI** | Correct Confident Law Identification | 30 (37.5%) | 30 (37.5%) | 30 (37.5%) |
| **SGE** | Successful Grammar Expansion | 0 (0.0%) | 2 (2.5%) | 0 (0.0%) |
| **ICLI** | Incorrect Confident Law Identification (FCI) | **20 (25.0%)** | **0 (0.0%)** | **0 (0.0%)** |
| **CADE** | Correct Abstention on Inadequate Models | 30 (37.5%) | 0 (0.0%) | 0 (0.0%) |
| **UGE** | Unsuccessful Grammar Expansion (Abstain) | 0 (0.0%) | 30 (37.5%) | 30 (37.5%) |
| **IADE** | Incorrect Abstention (Over-conservatism) | 0 (0.0%) | 18 (22.5%) | 20 (25.0%) |
| **NF** | Numerical Failure | **0 (0.0%)** | **0 (0.0%)** | **0 (0.0%)** |

---

## 3. Selective Risk vs Population Accuracy

### Definitions:
- **Coverage:** Fraction of total episodes where the system outputs an identified law:
  $$\text{Coverage} = \frac{|\{ \text{CCLI}, \text{SGE}, \text{ICLI} \}|}{N}$$
- **Selective Risk:** Fraction of covered decisions that are incorrect:
  $$\text{Selective Risk} = \frac{|\{ \text{ICLI} \}|}{|\{ \text{CCLI}, \text{SGE}, \text{ICLI} \}|}$$
- **Population Risk:** Fraction of total episodes that are false identifications:
  $$\text{Population Risk} = \frac{|\{ \text{ICLI} \}|}{N}$$

### Evaluated Results:
1. **M5.4 Baseline:**
   - Coverage: $50 / 80 = 62.50\%$
   - Correct Discoveries: $30 / 80 = 37.50\%$
   - False Discoveries (ICLI): $20 / 80 = 25.00\%$
   - **Selective Risk:** $\frac{20}{50} = \mathbf{40.00\%}$
   - Population Risk: $25.00\%$

2. **Milestone M5.6.2 (Active Model Criticism):**
   - Coverage: $30 / 80 = 37.50\%$
   - Correct Discoveries: $30 / 80 = 37.50\%$
   - False Discoveries (ICLI): $0 / 80 = 0.00\%$
   - **Selective Risk:** $\frac{0}{30} = \mathbf{0.00\%}$
   - Population Risk: $\mathbf{0.00\%}$

---

## 4. Hypothesis Testing and Significance

### Test 1: Selective Risk Reduction (M5.4 Baseline vs M5.6.2 Active Criticism)
- Contingency: 20 discordant pairs (M5.4 made 20 false identifications; M5.6.2 made 0).
- McNemar's exact two-sided test:
  $$p = 2^{-20} \approx 9.54 \times 10^{-7}$$
- **Result:** Highly statistically significant reduction in false discoveries ($p < 10^{-6}$).

### Test 2: Active Model Criticism vs Passive Adequacy
- False Confident Identifications: 0 in Active vs 0 in Passive ($p = 1.000$, parity).
- Discovery on Class A: 30 in Active vs 30 in Passive ($p = 1.000$, parity).
- Trajectory Query Cost on Class A:
  - Active: mean $2.00 \pm 0.00$ queries.
  - Passive: mean $2.37 \pm 0.61$ queries.
  - Paired t-test: $t = -3.27$, $p = 0.0028$.
- **Result:** Statistically significant query reduction (-15.5% overall on Class A, -35.5% on Newell-Whitehead-Segel, $p < 0.005$).

---

## 5. Bootstrap Confidence Intervals (10,000 resamples)
- M5.6.2 Correct Discoveries on Class A: **100.0%** ($95\%$ BCa CI: $[100.0\%, 100.0\%]$)
- M5.6.2 False Confident Identification Rate: **0.00%** ($95\%$ BCa CI: $[0.00\%, 0.00\%]$)
- M5.4 False Confident Identification Rate: **25.00%** ($95\%$ BCa CI: $[16.25\%, 35.00\%]$)
- Difference in Selective Risk: **-40.00 percentage points** ($95\%$ BCa CI: $[-52.17\%, -27.78\%]$)
