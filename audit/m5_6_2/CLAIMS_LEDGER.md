# Project NOMOS — Milestone M5.6.2 Scientific Claims Ledger
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Scope:** Formal Verification of All Milestone Claims  

---

| Claim ID | Formal Claim | Supporting Artifact & Evidence | Verification Status | Verdict |
| :---: | :--- | :--- | :--- | :---: |
| **C-01** | The `is_exact_match <= 0.025` bypass was removed; all candidates must satisfy mandatory weak-form error, whitening, and vector-field NRMSE. | `nomos/closed_loop/model_adequacy.py:244-275`, `tests/m5_6_2/test_m5_6_2_correctness.py` | Verified in unit test and benchmark traces. | **VERIFIED** |
| **C-02** | `m561_expo_303` (Sine-diffusion misspecified polynomial) and Rational-Kinetics at $T=0.80$ are rejected rather than falsely accepted. | `audit/m5_6_2/AUTHORITATIVE_DECISIONS.csv` (rows 33, 46), `reproduce_defects.py` | Both cases correctly abstained on (`UGE` / `MODEL_INADEQUATE`). | **VERIFIED** |
| **C-03** | Newly expanded candidate hypotheses require holdout validation on an independent subsequent observation. | `nomos/closed_loop/controller.py:165-225`, `test_m5_6_2_correctness.py` | Enforced by `post_expansion_validation_pending` and `fitted_on_experiment_id`. | **VERIFIED** |
| **C-04** | Porous Medium Diffusion numerical overflow ($10^{33}$) is eliminated; zero numerical failures (`NF = 0`) across all 10 seeds. | `audit/m5_6_2/AUTHORITATIVE_DECISIONS.csv` (Porous Medium rows 60-69), `porous_medium_solver.py` | All 10 seeds completed with finite, mass-conserving fields. `NF = 0`. | **VERIFIED** |
| **C-05** | Confidence scores are non-zero, continuous in $[0, 1]$, and monotonic with empirical evidence. | `audit/m5_6_2/RISK_COVERAGE.csv`, `CONFIDENCE_SCORE_REPAIR.md` | Mean confidence for accepted Class A is 0.627; abstentions bounded $\le 0.084$. | **VERIFIED** |
| **C-06** | All 9/9 previously successful physical discoveries within representable systems are retained. | `audit/m5_6_2/CONFUSION_MATRIX.csv`, `AUTHORITATIVE_DECISIONS.csv` | 30/30 Class A episodes (KdV, Burgers, NWS) identified (`CCLI = 30`). | **VERIFIED** |
| **C-07** | False confident identification rate is reduced from 20/80 (25.0%) to 0/80 (0.0%). | `audit/m5_6_2/CONFUSION_MATRIX.csv` | 0 ICLI in Passive and Active across all 80 episodes. | **VERIFIED** |
| **C-08** | Selective risk is reduced from 40.0% (20/50) in M5.4 Baseline to 0.00% (0/30) in M5.6.2. | `audit/m5_6_2/STATISTICAL_ANALYSIS.md` | McNemar exact two-sided test $p < 10^{-6}$. | **VERIFIED** |
| **C-09** | Safety improvement stems entirely from adequacy auditing; active acquisition provides sample efficiency (-35.5% queries on NWS). | `audit/m5_6_2/ATTRIBUTION_COMPARISON.csv`, `ACTIVE_VS_PASSIVE_ATTRIBUTION.md` | FCI parity (0 vs 0); NWS query reduction from 3.10 to 2.00 ($p < 0.005$). | **VERIFIED** |
| **C-10** | All 129 baseline regression tests pass with zero regressions (134/134 tests green). | `audit/m5_6_2/TEST_RESULTS.txt` | 134 passed in 84.06s. | **VERIFIED** |
| **C-11** | All decisions stem from live sequential episode traces without manual or post-hoc table overwrites. | `audit/m5_6_2/SEQUENTIAL_VALIDITY.md`, `AUTHORITATIVE_DECISIONS.csv` | 80/80 traces validated with 0 monotonicity violations. | **VERIFIED** |
| **C-12** | Model adequacy transfer holds for Burgers at $T \ge 0.50$ and prevents false acceptance in Rational-Kinetics at all horizons. | `audit/m5_6_2/CALIBRATION_TRANSFER.md`, `CALIBRATION_TRANSFER_DATA.csv` | Correct abstention on Rational Kinetics across $T \in [0.20, 1.20]$. | **VERIFIED** |
