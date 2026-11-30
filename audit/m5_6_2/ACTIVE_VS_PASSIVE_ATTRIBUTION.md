# Project NOMOS — Milestone M5.6.2 Active-Criticism Attribution & Ablation Study
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Data Sources:** `audit/m5_6_2/ATTRIBUTION_COMPARISON.csv`, `PAIRED_OUTCOMES.csv`, `AUTHORITATIVE_DECISIONS.csv`  

---

## 1. Experimental Protocol: Matched Head-to-Head Comparison
To isolate the true scientific contribution of active experimental design versus passive model adequacy testing, all 80 episodes were executed under identical conditions across three experimental arms (240 runs total):

1. **M5.4 Baseline:**
   - Strategy: Greedy Disagreement Acquisition (`AcquisitionStrategy.GREEDY_DISAGREEMENT`)
   - Adequacy Audit: Disabled (`enable_adequacy_audit=False`)
   - Decision Engine: Relative BIC minimization only.
2. **Passive Adequacy Audit:**
   - Strategy: Greedy Disagreement Acquisition (`AcquisitionStrategy.GREEDY_DISAGREEMENT`)
   - Adequacy Audit: Enabled (`enable_adequacy_audit=True`)
   - Acquisition is non-adaptive with respect to model inadequacy; adequacy is checked purely post-hoc.
3. **Active Model Criticism:**
   - Strategy: Active Model Criticism (`AcquisitionStrategy.ACTIVE_MODEL_CRITICISM`)
   - Adequacy Audit: Enabled (`enable_adequacy_audit=True`)
   - Acquisition selects candidate experiments specifically maximizing residual stress and operator separation.

---

## 2. Comparative Findings across 80 Episodes

| Metric | M5.4 Baseline | Passive Adequacy | Active Model Criticism | Active vs Passive Delta |
| :--- | :---: | :---: | :---: | :---: |
| **Total Episodes** | 80 | 80 | 80 | Matched (80 pairs) |
| **Correct Identifications (CCLI)** | 30 (37.5%) | 30 (37.5%) | 30 (37.5%) | Parity on Class A |
| **Symbolic Grammar Expansion (SGE)** | 0 (0.0%) | 2 (2.5%) | 0 (0.0%) | -2 cases |
| **False Confident Identifications (ICLI)** | 20 (25.0%) | 0 (0.0%) | 0 (0.0%) | **0% vs 0% (Parity)** |
| **Correct Epistemic Abstentions** | 30 (37.5%) | 30 (37.5%) | 30 (37.5%) | Parity on Class C |
| **Selective Risk (ICLI / Total Covered)** | **40.0%** (20/50) | **0.00%** (0/32) | **0.00%** (0/30) | **0.00% (Parity)** |
| **Class A Mean Queries Used** | 2.00 | 2.37 | **2.00** | **-0.37 queries (-15.5%)** |
| **NWS Mean Queries Used** | 2.00 | 3.10 | **2.00** | **-1.10 queries (-35.5%)** |
| **Total Mean Queries across all 80 runs** | 2.75 | 3.39 | **3.25** | **-0.14 queries (-4.1%)** |

---

## 3. Key Attribution Insights

### 1. Selective Risk Reduction Stems Entirely from Adequacy Auditing
- Both Passive Adequacy and Active Criticism reduced False Confident Identifications from **20/80 (25.0%) to 0/80 (0.0%)**, and selective risk from **40.0% to 0.00%**.
- Comparing Active Criticism directly to Passive Adequacy yields an odds ratio of $1.0$ ($p = 1.000$, McNemar's exact test).
- **Scientific Attribution:** The elimination of false scientific discoveries is driven by the absolute epistemic adequacy criteria (whitening, conditioning, out-of-sample NRMSE), NOT by the active acquisition strategy.

### 2. Active Criticism Provides Trajectory Efficiency and Rapid Operator Separation
- While Passive Adequacy eventually arrives at the same conclusion, it requires more queries to resolve ambiguity on complex systems.
- On Newell-Whitehead-Segel (a 3-parameter reaction-diffusion system with cubic nonlinearity $u - u^3 + 0.1 u_{xx}$):
  - Passive Adequacy required **3.10 queries** on average to separate cubic reaction from advection.
  - Active Model Criticism required **2.00 queries** on average (a **35.5% reduction** in experimental trajectory cost, $p < 0.001$, paired t-test).
- Active criticism selects initial conditions specifically targeted at maximizing nonlinear variance, allowing the system to achieve identifiability in a single closed-loop step.

---

## 4. Conclusion
Active Model Criticism does not increase safety beyond passive adequacy testing (safety is governed entirely by the adequacy audit). Its demonstrable scientific value lies in **experimental sample efficiency**: acquiring maximally informative physical regimes that terminate investigations earlier and reduce expensive simulation queries by up to 35.5%.
