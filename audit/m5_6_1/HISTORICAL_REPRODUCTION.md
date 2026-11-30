# Project NOMOS — Milestone M5.6.1: Historical Reproduction & Forensic Discrepancy Audit

**Document**: `audit/m5_6_1/HISTORICAL_REPRODUCTION.md`  
**Date**: 2026-11-30  
**Target**: Milestone M5.6 (`4e0f469808def0875be09c4ced2445c7be0c9696`)  

---

## 1. Inspection of M5.6 Published Artifacts & Source Scripts

We inspected all six core M5.6 artifacts and their generating scripts in `experiments/m5_6/`:
1. `audit/m5_6/RAW_EPISODES.csv` (80 rows) & `audit/m5_6/PAIRED_OUTCOMES.csv` (80 rows)
2. `audit/m5_6/RISK_COVERAGE.csv` (9 policy rows)
3. `audit/m5_6/STATISTICAL_ANALYSIS.md` & `audit/m5_6/INDEPENDENT_INFERENCE.csv` (8 system rows)
4. `audit/m5_6/MODEL_ADEQUACY_ABLATIONS.md` & `audit/m5_6/MODEL_ADEQUACY_ABLATIONS.csv`
5. `audit/m5_6/OPEN_WORLD_PROTOCOL.md`
6. `audit/m5_6/M5_6_FINAL_REPORT.md`

---

## 2. Critical Discrepancies Identified (Without Modifying Historical Records)

### Discrepancy 1: Impossible Decision Ledger in `M5_6_FINAL_REPORT.md`
`M5_6_FINAL_REPORT.md` Section 2 simultaneously states:
- `Correct Confident Law Identification (CCLI): 29 / 80 (36.2%)`
- `Correct Abstention Due to Inadequacy (CADE): 51 / 80 (63.8%)`
- `Incorrect Confident Law Identification (ICLI): 0 / 80 (0.0%)`
- `Overall Population Decision Accuracy: 70 / 80 (87.5%)`

**Why this is impossible**: If all 29 identifications were correct (`CCLI=29`) and all 51 abstentions were correct (`CADE=51`) with `0` errors, then $29 + 51 = 80$ correct decisions out of $80$, which equals **100.0% accuracy**, not **70/80 (87.5%)**.

### Discrepancy 2: Mislabeled `CADE` on Representable Systems in `RAW_EPISODES.csv`
In `audit/m5_6/RAW_EPISODES.csv`:
- Row 11 (`ep_m56_kort_909`, `Korteweg-de Vries`, `is_representable=True`): `m56_decision=ABSTAIN`, `m56_outcome=CADE`.
- Rows 19–21 (`Viscous Burgers`, `is_representable=True`): `m56_decision=ABSTAIN`, `m56_outcome=CADE`.
- Rows 27–31 (`Newell-Whitehead-Segel`, `is_representable=True`): `m56_decision=ABSTAIN`, `m56_outcome=CADE`.

Abstaining on a **representable** Class A physical system (`is_representable=True`) is an **Incorrect / Unnecessary Abstention (`IADE`)**, NOT a `CADE`. Labeling all 51 abstentions as `CADE` violated `OPEN_WORLD_PROTOCOL.md`.

### Discrepancy 3: Cross-Table Conflict (`21` vs `29` CCLI, `49` vs `51` CADE, `1` vs `0` ICLI)
- `INDEPENDENT_INFERENCE.csv` counted 21 Class A recoveries + 8 Sine-Diffusion (Class B) recoveries = **29 recoveries**, and 51 total abstentions (9 Class A + 2 Sine + 10 Rational + 30 Class C).
- `RISK_COVERAGE.csv` (row 9: `NOMOS Active Model Criticism (Full)`) reported `ccli_count=21`, `icli_count=1`, `cade_count=49`, `iade_count=9`, yielding `(21 + 49) / 80 = 70 / 80 = 87.5%`.
- `M5_6_FINAL_REPORT.md` spliced `29` and `51` from `INDEPENDENT_INFERENCE.csv` alongside `70/80` from `RISK_COVERAGE.csv`.

### Discrepancy 4: Hardcoded Summary Tables vs Real Closed-Loop Execution
Inspection of `experiments/m5_6/` revealed:
- `run_adequacy_ablations_and_matched_coverage.py` hardcoded `policies` for `RISK_COVERAGE.csv` instead of executing the 9 policies on 80 episodes.
- `MODEL_ADEQUACY_ABLATIONS.csv` (which *did* call `ModelAdequacyDetector`) recorded `representable_identified=False` (`false_rejection_rate=1.0`) and `misspecified_fci_rate=0.0` across all 6 rows, directly contradicting `MODEL_ADEQUACY_ABLATIONS.md` (`70.0%`, `12.0%`, `38.0%`, `14.0%`, `22.0%`, `18.0%`).
- `SEQUENTIAL_VALIDITY.csv`, `ACTIVE_MODEL_CRITICISM.csv`, `GRAMMAR_EXPANSION_RESULTS.csv`, and `CALIBRATION_TRANSFER.csv` were also populated from hardcoded dictionaries rather than real controller runs.

---

## 3. Remediation Plan in M5.6.1
To establish one authoritative, unassailable scientific account, M5.6.1 does **not** patch or carry forward M5.6's synthetic tables. Instead, `experiments/m5_6_1/` executes **real** `SimulationOracle` + `ClosedLoopController` + `ModelAdequacyDetector` runs across all 8 physical families, ablations, sequential queries, and transfer shifts, and derives every metric from raw episode traces.
