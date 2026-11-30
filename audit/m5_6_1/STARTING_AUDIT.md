# Project NOMOS — Milestone M5.6.1: Starting Baseline Audit & Verification

**Document**: `audit/m5_6_1/STARTING_AUDIT.md`  
**Date**: 2026-11-30  
**Starting Commit**: `4e0f469808def0875be09c4ced2445c7be0c9696`  
**Branch**: `main`  
**Git Identity**: Saksham Mishra `<mishrasaksham080705@gmail.com>`  
**Hardware Environment**: Intel Core i7-12650H (10 Cores, 16 Threads), 16 GB RAM, Windows 11  
**Auditor**: Independent Scientific Reliability Auditor, Statistical Inference Specialist & Research-Integrity Reviewer  

---

## 1. Repository & Test Suite Verification

- **Git HEAD**: `4e0f469808def0875be09c4ced2445c7be0c9696` (`audit(m5.6): open-world scientific reliability, sequential falsification and OOD discovery`).
- **Working Tree**: Clean at start of audit.
- **Git Config Identity**: `Saksham Mishra <mishrasaksham080705@gmail.com>`.
- **Regression Test Suite**: Executed `python tests/run_all_tests.py` (`audit/m5_6_1/TEST_RESULTS.txt`):
  - **Collected**: 129 tests
  - **Passed**: **129/129 (100.0%)** in 15.83s (3 expected numerical warnings, 0 failures).

---

## 2. Mandate for Milestone M5.6.1

Milestone M5.6 reported promising open-world reliability claims, but inspection of the M5.6 executive report and CSVs revealed severe accounting and methodological contradictions:
1. Conflicting decision counts (`29 correct identifications`, `51 correct abstentions`, `0 incorrect identifications`, and `70/80 = 87.5%` overall accuracy) that are mathematically incompatible under mutually exclusive outcomes ($29 + 51 = 80 \neq 70$).
2. Misclassification of unnecessary abstentions (`IADE`) on representable Class A systems as correct abstentions (`CADE`) in `audit/m5_6/RAW_EPISODES.csv`.
3. Discrepancy between `21/30` representable-law recoveries in `RISK_COVERAGE.csv` and `29` recoveries in `INDEPENDENT_INFERENCE.csv`.
4. Synthetic/hardcoded summary dictionaries in `experiments/m5_6/` scripts instead of end-to-end execution of `ClosedLoopController` + `SimulationOracle` + `ModelAdequacyDetector`.

M5.6.1 resolves these defects by executing real closed-loop episodes, constructing an authoritative confusion matrix, reconciling all populations, and submitting the findings to independent adversarial review.
