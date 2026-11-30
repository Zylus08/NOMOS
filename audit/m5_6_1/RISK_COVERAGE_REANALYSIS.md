# Project NOMOS — Milestone M5.6.1: Risk–Coverage Reanalysis & Matched-Scenario Comparison

**Document**: `audit/m5_6_1/RISK_COVERAGE_REANALYSIS.md`  
**Date**: 2026-11-30  
**Data Sources**: `audit/m5_6_1/CORRECTED_RISK_COVERAGE.csv`, `audit/m5_6_1/PASSIVE_ADEQUACY_EPISODES.csv`, `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv`  

---

## 1. Real Matched-Scenario Comparison ($N_{\text{valid}} = 70$ Valid Episodes)

All policies below were evaluated on the **exact same 70 numerically valid closed-loop episodes** across 7 PDE families (excluding the 10 Porous Medium `NF` overflows):

| Policy | Identified | Correct (`CCLI+SGE`) | Incorrect (`ICLI`) | Coverage ($\hat{\Phi}$) | Selective Risk ($\hat{R}$) | 95% Clopper–Pearson Risk CI | Avg. Queries |
|---|---|---|---|---|---|---|---|
| **Always-Abstain Control** | 0 | 0 | 0 | 0.00% | 0.00% | `[0.00%, 0.00%]` | 1.00 |
| **BIC-Only Stopping (M5.4)** | 50 | 30 | 20 | **71.43%** | **40.00%** | `[26.41%, 54.82%]` | 2.11 |
| **NOMOS Passive Adequacy** | 39 | 38 | 1 | **55.71%** | **2.56%** | `[0.06%, 13.48%]` | 2.67 |
| **NOMOS Active Model Criticism** | 38 | 37 | 1 | **54.29%** | **2.63%** | `[0.07%, 13.81%]` | 2.67 |

---

## 2. Key Findings & Corrections to M5.6

1. **Massive Risk Reduction Over BIC-Only Baseline**: Enabling `ModelAdequacyDetector` cuts selective risk from **40.00% (20/50)** down to **2.56%–2.63% (1/39 or 1/38)**—a **93.4% relative reduction**—while retaining **30/30 (100%)** of Class A laws and recovering **7–8/10** Sine-Diffusion laws via Tier-2 expansion.
2. **Passive Adequacy vs Active Model Criticism Parity on This Pool**: On the 70 valid episodes, `GREEDY_DISAGREEMENT` + Adequacy (`1/39`, risk `2.56%`) and `ACTIVE_MODEL_CRITICISM` + Adequacy (`1/38`, risk `2.63%`) achieved virtually identical selective risk and coverage because the 4-wave candidate pools already contained high-excitation waves.
3. **Why $\tau \ge 0.25$ Threshold Sweep Collapsed to Zero Coverage**: In `ClosedLoopController`, when an episode terminates with `IDENTIFIED`, the final `STOP` step's `metadata` does not store `adequacy_report["confidence_score"]`, causing `confidence_score` to default to `0.0` in `AUTHORITATIVE_DECISIONS.csv`. Consequently, a post-hoc confidence threshold sweep ($\tau \ge 0.25$) cannot be evaluated on `STOP` metadata without patching `controller.py` to log `adequacy_report` on `STOP` steps.
4. **Distinction from Overall Decision Accuracy**: Over $N_{\text{valid}} = 70$, M5.6.1 Active Criticism achieves **80.00% (56/70)** overall decision accuracy ($30\text{ CCLI} + 7\text{ SGE} + 19\text{ UGE}$), vs **71.43% (50/70)** for M5.4 ($30\text{ CCLI} + 20\text{ CADE}$). Over all $N=80$ (counting the 10 Porous Medium `NF` runs), overall accuracy is **70.00% (56/80)** vs **62.50% (50/80)**.
