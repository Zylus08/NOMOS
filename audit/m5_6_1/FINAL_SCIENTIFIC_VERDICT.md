# Project NOMOS — Milestone M5.6.1: Final Scientific Verdict & Acceptance Gates

**Document**: `audit/m5_6_1/FINAL_SCIENTIFIC_VERDICT.md`  
**Date**: 2026-11-30  
**Starting Commit**: `4e0f469808def0875be09c4ced2445c7be0c9696`  
**Git Identity**: Saksham Mishra `<mishrasaksham080705@gmail.com>`  
**Hardware**: Intel Core i7-12650H, 16 GB RAM, Windows 11  
**Overall Verdict**: **RECONCILED WITH QUALIFICATIONS (6 PASS, 6 PARTIAL, 0 FAIL)**

---

## 1. Executive Summary

Milestone M5.6.1 resolved the accounting contradictions in M5.6 by replacing synthetic summary tables with **160 real closed-loop executions** (`AUTHORITATIVE_DECISIONS.csv`) and **70 real passive-adequacy comparisons** (`PASSIVE_ADEQUACY_EPISODES.csv`), audited by three independent adversarial reviewers.

- **Verified Decision Accounting ($N=80$)**: `CCLI=30`, `SGE=7`, `ICLI=1`, `CADE=0`, `UGE=19`, `IADE=13`, `NF=10` (sum = 80).
- **Selective Risk**: Reduced from **40.00% (20/50)** in M5.4 to **2.63% (1/38)** in M5.6.1 Active Criticism (95% CP CI `[0.067%, 13.81%]`) and **2.56% (1/39)** in Passive Adequacy.
- **Useful Coverage Retained**: **30/30 (100%)** Class A recovery + **7/10 (70%)** Sine-Diffusion recovery = **37/80 (46.25%)** discovery accuracy (**52.86%** on $N_{\text{valid}}=70$).
- **Key Defects Uncovered**: (1) `is_exact_match <= 0.025` bypasses spatial whitening and NRMSE in `model_adequacy.py`; (2) Tier-2 expanded hypotheses are evaluated in-sample on the expansion field; (3) $N_{\text{families}}=7$ yields $\text{ICC}=0.9455$, making family-level sign/Wilcoxon tests non-significant ($p=1.000 / 0.276$); (4) OOD calibration thresholds fail on $T=0.2$ Burgers and $T=0.80$ Rational-Kinetics.

---

## 2. Independent Scientific Acceptance Gates

| Gate | Criterion | Verdict | Justification |
|---|---|---|---|
| **Gate 1** | Historical Reproducibility | **PASS** | 129/129 tests passed in 15.83s; all M5.6 contradictions documented cleanly. |
| **Gate 2** | Decision Accounting Correctness | **PASS** | All 80 episodes map to mutually exclusive outcomes summing to 80; $N=80$ and $N_{\text{valid}}=70$ reported separately. |
| **Gate 3** | Evaluation Population Consistency | **PASS** | All cohorts (M5.5.1, M5.6.1 $N=80/70$, Passive $N=70$, Classes A/B/C) strictly separated. |
| **Gate 4** | Risk–Coverage Validity | **PARTIAL** | Real risk drops from 40.00% to 2.63% (`1/38`), but $\tau \ge 0.25$ sweeps could not be evaluated due to `confidence_score=0.0` metadata mismatch (fixed in script for future runs). |
| **Gate 5** | Statistical Independence | **PARTIAL** | Episode McNemar $p=2.10\times 10^{-5}$, but $\text{ICC}=0.9455$, $N_{\text{eff}}=7.36$; family-level tests ($N=7$) are non-significant ($p=1.000, 0.276$). |
| **Gate 6** | Sequential Validity | **PARTIAL** | Per-query histories reconstructed ($0\% \to 2.5\%$ cumulative `ICLI`), refuting M5.6's `44% -> 0%`; no formal anytime-valid guarantee exists. |
| **Gate 7** | Model Inadequacy Detection | **PARTIAL** | Cuts FCI on Sine & Rational to 0/20 and Class C to 1/20, but `is_exact_match` whitening/NRMSE bypass caused `m561_expo_303` and `Rational T=0.80` FCI. |
| **Gate 8** | Useful Identification Coverage | **PASS** | Retains 30/30 Class A + 7/10 Sine (`37/70 = 52.86%` valid discovery accuracy). |
| **Gate 9** | Calibration Transfer | **PARTIAL** | Frozen thresholds fail on Burgers at $T=0.2$ (false reject) and Rational-Kinetics at $T=0.80$ (false accept). |
| **Gate 10** | Grammar Expansion Integrity | **PARTIAL** | 40/40 inadequacy detected, 7/10 Sine `SGE`, 19/20 Class C `UGE`, but `m561_expo_303` overfit post-expansion in-sample. |
| **Gate 11** | Independent Review | **PASS** | 3 independent adversarial reviewers executed reproducible audits and surfaced real code & statistical objections. |
| **Gate 12** | Manuscript Readiness | **PARTIAL** | Ready for internal revision; requires fixing `is_exact_match` bypass, post-expansion holdout gating, Porous Medium solver stability, and expanding independent PDE families. |
