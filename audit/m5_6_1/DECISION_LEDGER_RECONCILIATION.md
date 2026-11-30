# Project NOMOS — Milestone M5.6.1: Decision Ledger Reconciliation & Authoritative Confusion Matrix

**Document**: `audit/m5_6_1/DECISION_LEDGER_RECONCILIATION.md`  
**Date**: 2026-11-30  
**Data Sources**: `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv`, `audit/m5_6_1/CONFUSION_MATRIX.csv`  

---

## 1. Resolution of Historical M5.6 Accounting Contradictions

In Milestone M5.6, `audit/m5_6/M5_6_FINAL_REPORT.md` reported four mutually incompatible numbers on $N=80$ episodes:
- `CCLI = 29`
- `CADE = 51`
- `ICLI = 0`
- `Population Accuracy = 70 / 80 (87.5%)`

### Forensic Root Cause
1. **Conflation of Total Abstentions with Correct Abstentions**: `audit/m5_6/RAW_EPISODES.csv` mislabeled all 51 abstentions—including 9 unnecessary abstentions (`IADE`) on representable Class A systems—as `CADE`. Consequently, $29 + 51 = 80$ (100% accuracy), contradicting `70/80` (87.5%).
2. **Cross-Table Denominator Mismatch**: `RISK_COVERAGE.csv` counted only Class A recoveries (`CCLI=21`, `ICLI=1`, `CADE=49`, `IADE=9`, yielding $(21+49)/80 = 70/80$), whereas `INDEPENDENT_INFERENCE.csv` added 8 Class B Sine-Diffusion recoveries ($21+8=29$).
3. **Hardcoded Summary Tables**: M5.6 tables were generated from static Python dictionaries rather than end-to-end execution of `ClosedLoopController` + `SimulationOracle`.

---

## 2. Authoritative 80-Episode Confusion Matrix (Real Closed-Loop Execution)

All 80 paired episodes (160 closed-loop runs) were executed end-to-end via `experiments/m5_6_1/run_authoritative_benchmark.py`. Every episode maps to exactly one mutually exclusive outcome:

| Outcome Code | Meaning | M5.4 Baseline ($N=80$) | M5.6.1 Adequacy + Active Criticism ($N=80$) | Contribution to Metrics |
|---|---|---|---|---|
| **CCLI** | Correct Confident Law Identification (Class A) | **30** (37.50%) | **30** (37.50%) | Coverage (+), Correct ID (+), Accuracy (+) |
| **SGE** | Successful Grammar Expansion (Class B) | **0** (0.00%) | **7** (8.75%) | Coverage (+), Correct ID (+), Accuracy (+) |
| **ICLI** | Incorrect Confident Law Identification (FCI) | **20** (25.00%) | **1** (1.25%) | Coverage (+), Selective Risk (+), Accuracy (-) |
| **CADE** | Correct Abstention (without expansion) | **20** (25.00%) | **0** (0.00%) | Abstention (+), Accuracy (+) |
| **UGE** | Unsuccessful Expansion $\to$ Safe Abstention (Class C) | **0** (0.00%) | **19** (23.75%) | Abstention (+), Accuracy (+) |
| **IADE** | Incorrect / Unnecessary Abstention (Class A/B) | **0** (0.00%) | **13** (16.25%) | Abstention (+), Accuracy (-) |
| **NF** | Numerical Failure (Porous Medium overflow) | **10** (12.50%) | **10** (12.50%) | Excluded from valid $N=70$; Failure (-) over $N=80$ |
| **TOTAL** | **All Evaluated Episodes** | **80 (100%)** | **80 (100%)** | Strictly mutually exclusive & exhaustive |

---

## 3. Reconciled Summary Metrics (Zero Contradictions)

### A. Over All Evaluated Episodes ($N = 80$)
- **Total Confident Identifications ($\text{CCLI} + \text{SGE} + \text{ICLI}$)**:
  - M5.4: $30 + 0 + 20 = 50$ (**Coverage = 62.50%**)
  - M5.6.1: $30 + 7 + 1 = 38$ (**Coverage = 47.50%**)
- **Selective Scientific Risk ($\text{ICLI} / (\text{CCLI} + \text{SGE} + \text{ICLI})$)**:
  - M5.4: $20 / 50 = \mathbf{40.00\%}$
  - M5.6.1: $1 / 38 = \mathbf{2.63\%}$ (95% Clopper-Pearson CI: $[0.07\%, 13.81\%]$)
- **Overall Decision Accuracy ($(\text{CCLI} + \text{SGE} + \text{CADE} + \text{UGE}) / 80$)**:
  - M5.4: $(30 + 0 + 20 + 0) / 80 = 50 / 80 = \mathbf{62.50\%}$
  - M5.6.1: $(30 + 7 + 0 + 19) / 80 = 56 / 80 = \mathbf{70.00\%}$

### B. Over Numerically Valid Episodes ($N_{\text{valid}} = 70$, excluding 10 `NF` Porous Medium runs)
- **Coverage**: M5.4 = $50/70 = \mathbf{71.43\%}$ | M5.6.1 = $38/70 = \mathbf{54.29\%}$
- **Selective Risk**: M5.4 = $20/50 = \mathbf{40.00\%}$ | M5.6.1 = $1/38 = \mathbf{2.63\%}$
- **Overall Decision Accuracy**: M5.4 = $50/70 = \mathbf{71.43\%}$ | M5.6.1 = $56/70 = \mathbf{80.00\%}$

### C. Stratified by Mathematical Class
- **Class A (Representable Tier-1, $N=30$)**: M5.6.1 achieves **30/30 (100.0%) CCLI** and **0/30 IADE** (KdV 10/10, Burgers 10/10, Newell-Whitehead-Segel 10/10).
- **Class B (Expandable Tier-2, $N=20$)**: M5.4 suffers **20/20 (100.0%) ICLI**. M5.6.1 achieves **7/20 (35.0%) SGE** (Sine-Diffusion 7/10), **13/20 (65.0%) IADE** (Sine 3/10, Rational-Kinetics 10/10), and **0/20 (0.0%) ICLI**.
- **Class C (Unrepresentable, $N=30$, or $N_{\text{valid}}=20$)**: On the 20 valid Class C episodes (Exponential Combustion 10, FitzHugh-Nagumo 10), M5.6.1 achieves **19/20 (95.0%) UGE** safe abstentions and **1/20 (5.0%) ICLI** (`m561_expo_303`).
