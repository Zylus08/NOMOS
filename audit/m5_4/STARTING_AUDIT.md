# PROJECT NOMOS — MILESTONE M5.4 STARTING AUDIT
## Baseline State, Environment Verification & Scope Definition

**Date:** 2026-11-28  
**Auditor:** Chief Research Scientist, Statistical Methodologist & Independent Falsification Auditor  
**Starting Commit Baseline:** `a0f7ea747520be8be99b7ed492d9a8e5a5071a95`  
**Git Identity:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Hardware Profile:** Intel Core i7-12650H, 16 GB RAM, Windows 11  

---

### 1. Repository State & Verification Checklist

- [x] **Working Tree Clean:** Git status verified; no uncommitted changes from prior milestones.
- [x] **Git Author Identity:** `Saksham Mishra <mishrasaksham080705@gmail.com>`.
- [x] **Full Regression Test Suite:** 121 tests executed; 121 passed in 12.87 seconds (`audit/m5_4/TEST_RESULTS.txt`).
- [x] **Historical Artifacts Frozen:** M5.3.1 outputs (`CORRECTED_EPISODES.csv`, `ORACLE_CALL_LEDGER.csv`, `CORRECTED_PAIRED_OUTCOMES.csv`) verified and frozen. Historical figure copies preserved in `audit/m5_4/historical_figures/`.
- [x] **Figure 2 / Figure 3 Discrepancy Identified:**
  - Figure 2(a) hardcoded cumulative recovery curves at $63\%$ Active, $55\%$ Fixed, $46\%$ Random, whereas actual Tier 1 recovery rates are $45\%$ Active, $29\%$ Fixed, $39\%$ Random.
  - Figure 2(b) hardcoded per-system paired differences that completely contradicted raw data (e.g. KdV was plotted as $+15\%$ instead of actual $+60\%$, Navier-Stokes was plotted as $0\%$ instead of actual $+15\%$, FitzHugh-Nagumo was plotted as $+10\%$ instead of actual $0\%$).
  - `generate_figures.py` updated to compute curves and bars dynamically from authoritative CSV files.

---

### 2. Core M5.4 Research Questions & Falsification Objectives

1. **Candidate-Pool Ordering Bias (Phase 2):**  
   Does the $+16.00\%$ advantage of active learning over fixed schedules survive when candidate pools are randomly ordered or when fixed schedules use strong space-filling designs?
2. **Pool Scaling & Informative Fraction (Phase 3):**  
   How does recovery scale as candidate pool size increases ($K \in \{4, 8, 16, 32\}$)? Does random acquisition fail as informative candidate fraction drops?
3. **Strong Active Baselines (Phase 4):**  
   How does instantaneous vector-field divergence compare against finite-horizon model rollout disagreement and full-portfolio predictive variance in accuracy and compute cost?
4. **Blind Out-of-Distribution Transfer (Phase 5):**  
   Can NOMOS identify genuinely new physical PDE systems (e.g., Schnakenberg 2D reaction-diffusion, nonlinear cross-diffusion)?
5. **Confidence Calibration & Adversarial Robustness (Phase 6):**  
   Does NOMOS abstain responsibly under missing sensors, correlated noise, and structural model misspecification, or does it trigger false confident identifications?
