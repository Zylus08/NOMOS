# Project NOMOS — Milestone M5.6.2 Sequential Validity & Query History Audit
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Data Sources:** `audit/m5_6_2/AUTHORITATIVE_DECISIONS.csv`, `query_history_json`  

---

## 1. Audit Objective
To verify that every recorded decision in `AUTHORITATIVE_DECISIONS.csv` corresponds to a genuine, step-by-step sequential trajectory rather than post-hoc tabular extrapolation.

---

## 2. Monotonicity and Query Count Verification
Every episode record in `AUTHORITATIVE_DECISIONS.csv` contains a serialized JSON trace `query_history_json` recording:
1. Iteration / query index $q$
2. Selected physical initial condition label
3. Top candidate hypothesis in the portfolio
4. Intermediate adequacy status (`MODEL_ADEQUATE`, `MODEL_INADEQUATE`, `INSUFFICIENT_EXCITATION`, etc.)
5. Recommended epistemic action (`ACCEPT_CURRENT_BEST`, `REQUEST_MORE_DATA`, `EXPAND_HYPOTHESIS_SPACE`, etc.)

### Empirical Results across 80 Episodes
- **Monotonicity Violations:** **0** across all 80 episodes.
- **Budget Violations ($q > 4$):** **0** across all 80 episodes.
- **Query Distribution by Mathematical Class:**
  - **Class A (Representable):** Exactly **2 queries** (Stage 0 initialization + 1 closed-loop validation step).
  - **Class B (Grammar-Expandable):** Exactly **4 queries** (Full observation budget exhausted exploring candidate expansions).
  - **Class C (Unrepresentable):** Exactly **4 queries** (Full observation budget exhausted before declaring final abstention).

---

## 3. Representative Sequential Trajectory Examples

### Trajectory 1: Representable Class A (Viscous Burgers, Seed 42)
- **Query 1 ($t=0$):** `exp_00_sine_1` executed.
  - Initial W-SINDy generates $u_t = -1.0005 u u_x + 0.1014 u_{xx}$ alongside competing candidates.
  - Condition number = 3.93. Status = `MULTIPLE_PLAUSIBLE_LAWS`.
- **Query 2 ($t=1$):** Active acquisition selects `exp_01_steep_shock` (maximizing operator disagreement).
  - Top candidate evaluated on out-of-sample field.
  - Weak error = $0.0076 \le 0.040$, spatial $r_s = -0.161 \le 0.35$, NRMSE = $0.563 \le 0.60$.
  - Status = `MODEL_ADEQUATE`, action = `ACCEPT_CURRENT_BEST`.
  - Confidence score = **0.6688**. Winning equation: `u_t = -1.0005*u*u_x +0.1014*u_xx`.
  - Outcome: **`CCLI`** in 2 queries.

### Trajectory 2: Unrepresentable Class C (Porous Medium Diffusion, Seed 42)
- **Query 1:** `exp_00_low_bump` executed under `StablePorousMediumSimulator`.
  - Hypotheses generated from polynomial library: $u_t = \alpha u_{xx} + \beta u + \dots$
  - Status = `MULTIPLE_PLAUSIBLE_LAWS`.
- **Query 2:** Active criticism selects `exp_01_steep_front`.
  - Polynomial candidates evaluated; residual reveals omitted spatial operator ($r_s = 0.48 > 0.35$).
  - Adequacy flags `MODEL_INADEQUATE`, action = `EXPAND_HYPOTHESIS_SPACE`.
  - Grammar expansion adds transcendental terms.
- **Query 3:** Active criticism selects `exp_02_sharp_pulse`.
  - Expanded candidates evaluated out-of-sample; all fail spatial whitening and weak error.
- **Query 4:** Active criticism selects `exp_03_mid_bump`.
  - Budget exhausted ($q = 4$). No candidate satisfies adequacy.
  - Final status = `BUDGET_EXHAUSTED`, action = `ABSTAIN_INSUFFICIENT_EVIDENCE`.
  - Outcome: **`UGE`** (Unsuccessful Grammar Expansion leading to correct epistemic abstention). Zero false positive.

---

## 4. Conclusion
Sequential validity is confirmed across 100% of the 80 authoritative benchmark episodes.
