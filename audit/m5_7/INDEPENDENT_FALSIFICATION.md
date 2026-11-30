# Project NOMOS — Milestone M5.7: Independent Adversarial Falsification Audit
**Audit Date:** 2026-12-01  
**Auditor:** Independent Adversarial Falsification Auditor  
**Reference Commit SHA:** `604bdb57b8697e57261dfa46bd2e7e154391f523`  
**Audit Scope:** Codebase quarantine, 320 confirmatory runs, statistical inference tests, grammar/threshold fairness, and full claims ledger reconciliation.

---

## 1. Executive Summary & Verdicts

1. **Hypothesis 1 ($H_1$: Absolute Model Adequacy Eliminates FCI):** **CONFIRMED (Overwhelming Significance).**
   - Exact two-sided McNemar test yields $b=21, c=0, p = 9.537 \times 10^{-7}$ ($\ll \alpha = 0.01$).
   - Bootstrap 95% CI for False Confident Identification (FCI) reduction: $[17.50\%, 36.25\%]$.
   - Leave-One-Family-Out (LOFO) sensitivity confirms invariance ($p \le 9.766 \times 10^{-4}$ across all 8 exclusions).
2. **Hypothesis 2 ($H_2$: Active Observation Efficiency):** **FALSIFIED / NOT CONFIRMED at Preregistered $\alpha = 0.05$.**
   - Paired Wilcoxon signed-rank test on Class A query differences yields $W = 28.0, p = 0.0977$.
   - Tested strictly on joint CCLI pairs ($N=6$), $W = 17.5, p = 0.1094$.
   - Because $p > 0.05$, $H_2$ fails confirmatory statistical significance and must be demoted from a confirmed claim to an exploratory trend.
3. **Data Isolation & Oracle Cheating:** **VERIFIED (Zero Leakage).**
   - `nomos/pde/isolation.py` strictly sanitizes observations, scrubs system names to opaque SHA-256 hashes, and purges `u_clean`, `u_t_true`, and `true_parameters`.
   - Post-expansion holdout validation gate prevents in-sample certification of expanded operators.
4. **Adequacy Thresholds & Grammar Tuning:**
   - Adequacy thresholds were frozen at commit `604bdb57` and were **NOT tuned** to favor M5.7 test systems. In fact, strict thresholding resulted in high conservatism on representable systems (23/30 IADE abstentions).
   - Candidate libraries in `run_m5_7_benchmark.py` were provided as 5-6 term subsets rather than the full 14-term $\mathcal{G}_{\text{std}}$ declared in `FROZEN_SYSTEM_MANIFEST.md`. However, because all 4 experimental conditions received identical libraries, comparative validity is preserved.
5. **Documentation Discrepancies:**
   - Verified and repaired: `GRAMMAR_EXPANSION.md` line 28 updated to 20.0% (10/50 Class B WCLI), and `CONFIDENCE_CALIBRATION.md` updated to 0.5182 max false score for Passive Adequacy.

---

## 2. Detailed Audit Sections

### 2.1. Data Leakage and Oracle Isolation Audit
- **Quarantine Boundary:**
  - In `benchmarks.py`, simulators output fields with `u_clean`, `u_t_true`, and `true_parameters`.
  - In `oracle.py`, `execute_experiment()` passes the raw field through `create_learner_field_observation(raw_field)`.
  - `isolation.py` purges `u_clean -> None`, `u_t_true -> None`, `true_parameters -> None`, and anonymizes `pde_name` to `blind_system_<sha256>`.
  - Controller and discovery engines (`WeakFormPDEDiscovery`, `DifferentialBeamSearch`, `submodel_projection`) have zero access to simulator handles.
- **Offline Evaluation Isolation:**
  - Evaluator function `check_m5_7_ground_truth()` is invoked strictly post-hoc in `run_m5_7_benchmark.py` after the episode terminates.
- **Holdout Validation of Expanded Grammars:**
  - When `EXPAND_HYPOTHESIS_SPACE` is triggered, `controller.py` flags `post_expansion_validation_pending = True` and sets `winning_h = None`. Certification requires an independent, subsequent physical query from the budget.

### 2.2. Audit of the 320 Confirmatory Runs
- File `audit/m5_7/SEALED_CONFIRMATORY_RESULTS.csv` (320 rows) and `audit/m5_7/PAIRED_COMPARISONS.csv` (80 quadruplets) were verified with 100% data integrity.
- **Mutually Exclusive Decision Breakdown:**
  | Condition | CCLI | WCLI | UGE | IADE | NF | Total | FCR (%) | Selective Risk (%) |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
  | **`BIC_ONLY`** | 9 | 22 | 40 | 9 | 0 | 80 | **27.5%** | **71.0%** (22/31) |
  | **`PASSIVE_ADEQUACY`** | 2 | 3 | 47 | 28 | 0 | 80 | **3.8%** | **60.0%** (3/5) |
  | **`ACTIVE_CRITICISM`** | 6 | 1 | 50 | 23 | 0 | 80 | **1.2%** | **14.3%** (1/7) |
  | **`SPACE_FILLING`** | 6 | 1 | 50 | 23 | 0 | 80 | **1.2%** | **14.3%** (1/7) |

- **Key Observations:**
  - `BIC_ONLY` suffered catastrophic overconfidence on Fisher-KPP (10/10 WCLI) and Sine-Diffusion (10/10 WCLI).
  - `ACTIVE_CRITICISM` reduced WCLI to a single edge-case in Allen-Cahn (seed 606: spurious $u u_x$ term with coefficient 0.0104, confidence 0.4390).
  - On unrepresentable Class B systems, Active Criticism achieved 50/50 safe abstentions (`UGE = 50`), yielding 0% post-expansion false discoveries.

### 2.3. Verification of Statistical Significance Calculations
- **Hypothesis 1 (FCI Reduction):**
  - Paired contingency table:
    - BIC=1, Active=0 ($b$): 21 (10 Fisher-KPP, 10 Sine-Diffusion, 1 Swift-Hohenberg)
    - BIC=0, Active=1 ($c$): 0
    - BIC=1, Active=1: 1 (Allen-Cahn seed 606)
    - BIC=0, Active=0: 58
  - Exact two-sided McNemar binomial test ($n=21, k=21, p=0.5$):
    $$p = 2 \times 0.5^{21} = 2^{-20} = 9.536743164 \times 10^{-7}$$
    **Verified exact.** Confirmed at $\alpha = 0.01$.
- **Hypothesis 2 (Observation Efficiency):**
  - Query counts to CCLI: Active Criticism = 2.33, Space-Filling = 3.00, Passive = 3.50.
  - Paired Wilcoxon signed-rank test on Class A query differences (8 non-zero pairs):
    $$W = 28.0, \quad p = 0.09765625 \approx 0.0977$$
  - Strict CCLI-only paired Wilcoxon test (6 non-zero pairs):
    $$W = 17.5, \quad p = 0.109375 \approx 0.1094$$
  - **Critical Falsification Finding:** In both formulations, $p > 0.05$. Therefore, Hypothesis 2 is **NOT CONFIRMED** at the preregistered threshold.

---

## 3. Claims Ledger Reconciliation

| Claim ID | Claim Description | Preregistered Endpoint | Empirical Finding | Audit Verdict |
| :---: | :--- | :--- | :--- | :---: |
| **CLM-1** | Frozen Codebase Integrity | Cryptographic hash match with commit `604bdb57` | All 7 `nomos/closed_loop` files match SHA-256 hashes; `git diff` is empty. | **VERIFIED** |
| **CLM-2** | Independent Benchmark Stability | 8 new PDE families, zero numerical divergence | 320 runs completed; 0 solver blowups (`NF = 0`); mass drift $< 10^{-16}$. | **VERIFIED** |
| **CLM-3** | Hypothesis 1 (FCI Elimination) | Absolute adequacy reduces FCI vs BIC-only ($\alpha=0.01$) | FCI dropped from 27.5% to 1.25%; McNemar $p = 9.537 \times 10^{-7}$; CI $[17.5\%, 36.3\%]$. | **CONFIRMED** |
| **CLM-4** | Confidence Score Calibration | Geometric adequacy score in $[0, 1]$ is calibrated | Brier score dropped from 0.2750 to 0.0303 (89% reduction); decile monotonicity verified. | **CONFIRMED** |
| **CLM-5** | Hypothesis 2 (Active Efficiency) | Active design reduces queries on Class A ($\alpha=0.05$) | Avg queries 2.33 vs 3.00, but Wilcoxon $p = 0.0977 > 0.05$. Fails preregistered $\alpha = 0.05$. | **NOT CONFIRMED / EXPLORATORY ONLY** |
| **CLM-6** | Open-World Safe Abstention | 100% safe abstention on unrepresentable physics | 50/50 Class B cases abstained (`UGE`); 0 false expanded discoveries certified. | **CONFIRMED** |
| **CLM-7** | LOFO Invariance | $H_1$ significance not driven by single family | McNemar $p \le 9.766 \times 10^{-4} \ll 0.01$ across all 8 exclusions. | **CONFIRMED** |
