# Project NOMOS — Milestone M5.6.1: Independent Adversarial Review Record

**Document**: `audit/m5_6_1/INDEPENDENT_REVIEW.md`  
**Date**: 2026-11-30  
**Execution**: Three independent `research` subagents invoked in parallel (`e24c8705`, `6948d18e`, `ae86a090`)  

---

## 1. Reviewer 1: Outcome Accounting Reviewer (`e24c8705-2c82-41a2-8ba9-b0c717d5fc70`)
- **Blind Protocol**: Inspected `AUTHORITATIVE_DECISIONS.csv`, `CONFUSION_MATRIX.csv`, `CORRECTED_RISK_COVERAGE.csv`, and `PASSIVE_ADEQUACY_EPISODES.csv` without seeing any certification verdict.
- **Verified Counts ($N=80$)**:
  - **M5.4**: `CCLI=30`, `ICLI=20`, `CADE=20`, `NF=10` (sum = 80). Coverage = `50/80 = 62.50%` (`50/70 = 71.43%` valid). Selective risk = `20/50 = 40.00%`. Discovery accuracy = `30/80 = 37.50%` (`30/70 = 42.86%` valid).
  - **M5.6.1 Active**: `CCLI=30`, `SGE=7`, `ICLI=1`, `CADE=0`, `UGE=19`, `IADE=13`, `NF=10` (sum = 80). Coverage = `38/80 = 47.50%` (`38/70 = 54.29%` valid). Selective risk = `1/38 = 2.63%`. Discovery accuracy = `37/80 = 46.25%` (`37/70 = 52.86%` valid). Overall decision accuracy (`CCLI+SGE+CADE+UGE`) = `56/80 = 70.00%` (`56/70 = 80.00%` valid).
  - **Passive Adequacy ($N_{\text{valid}}=70$)**: `CCLI=30, SGE=8, IADE=12, UGE=19, ICLI=1`. Coverage = `39/70 = 55.71%`. Selective risk = `1/39 = 2.56%`.
- **Objections Raised**:
  1. `confidence_score = 0.0` across all 80 rows in `AUTHORITATIVE_DECISIONS.csv`, causing $\tau \ge 0.25$ sweeps in `CORRECTED_RISK_COVERAGE.csv` to collapse to 0 coverage.
  2. Diagnostic columns (`weak_form_rel_err`, `condition_number`, `spatial_autocorr`, `temporal_autocorr`) were unpopulated (`NaN`), and `query_history_json` logged `action="UNKNOWN"`.
  3. Excluding 10 `NF` Porous Medium episodes from `CORRECTED_RISK_COVERAGE.csv` hides the 12.5% simulator failure rate unless reported alongside $N=80$.

---

## 2. Reviewer 2: Statistical Inference & Cluster Reviewer (`6948d18e-f76d-48d3-9ab0-31efb6c0bcd7`)
- **Verified Calculations ($N_{\text{valid}} = 70$)**:
  - Paired McNemar contingency `(M5.4 FCI, M5.6.1 FCI)`: $a=0, b=20, c=1, d=49$.
  - Exact two-sided McNemar $p$-value: $2.098 \times 10^{-5}$.
  - Clopper–Pearson 95% CIs: M5.6.1 Selective Risk ($1/38 = 2.63\%$) $\to [0.067\%, 13.81\%]$; Class C Valid FCI ($1/20 = 5.00\%$) $\to [0.127\%, 24.87\%]$.
- **Objections Raised**:
  1. **Severe Intra-Family Clustering**: One-way ANOVA on paired FCI differences across the 7 valid families ($m=10$ seeds/family) yields $\text{ICC} = 0.945455$, $\text{DEFF} = 9.5091$, and effective sample size $N_{\text{eff}} = 7.36$.
  2. **Non-Significant Family-Level Test**: At the physical-family cluster level ($k=7$), only 3 families have non-zero differences (`+1.0, +1.0, -0.1`). Family-level exact sign test gives **$p = 1.000$**; Wilcoxon signed-rank test gives **$p = 0.276$**. Thus, episode-level McNemar $p = 2.10 \times 10^{-5}$ is heavily anti-conservative if generalized to new PDE families.
  3. **Heterogeneous Pooling in Clopper–Pearson CIs**: Pooling Class A, Class B, and Class C into $1/38$ assumes homogeneous i.i.d. Bernoulli trials, which is violated.

---

## 3. Reviewer 3: Adequacy & Stopping Implementation Reviewer (`ae86a090-806c-4233-8196-224e4c7295b4`)
- **Code-Level Findings**:
  1. **Schema Mismatch (`run_authoritative_benchmark.py` vs `controller.py`)**: `ModelAdequacyReport.to_dict()` returns a flat dictionary stored directly in `step.metadata`, with no `"adequacy_report"` wrapper key. Reading `last_meta.get("adequacy_report", {})` caused `confidence_score=0.0` and missing diagnostics in `AUTHORITATIVE_DECISIONS.csv`. *(Fixed in `run_authoritative_benchmark.py`.)*
  2. **`is_exact_match` Bypass (`model_adequacy.py:246, 253`)**: `is_exact_match = (weak_form_rel_err <= 0.025)` short-circuits `is_adequate_fit = is_exact_match or (is_low_error and is_whitened)`, bypassing both `has_spatial_structure` ($r_s > 0.35$) and `vector_field_nrmse` ($> 0.50$). This directly caused **both** false acceptances: `m561_expo_303` (`r_s = 0.455 > 0.35`, `NRMSE = 0.536 > 0.50`, `weak_err = 0.0147 <= 0.025`) and `Rational-Kinetics T=0.80` (`NRMSE = 1.031 > 0.50`, `weak_err = 0.0128 <= 0.025`).
  3. **In-Sample Post-Expansion Certification (`controller.py:193-206`)**: `_expand_grammar_and_rehypothesize()` fits `h_expanded` on `resp.field`, and `audit_adequacy()` evaluates `observed_fields[-1]` (the **same** `resp.field`) in the same iteration without requiring a held-out post-expansion query.
  4. **Weak `parameter_deviation` (`model_adequacy.py:407-423`)**: Computes `max(0.0, weak_err0 - 0.04)` rather than comparing parameter vectors across regimes.
