# NOMOS Milestone M5.5.1 — Phase 0: Original Results Reproduction & Population Audit
**Independent Scientific Reliability Auditor**: Project NOMOS  
**Date**: November 2026  
**Artifact**: `audit/m5_5_1/ORIGINAL_RESULTS_REPRODUCTION.md`  
**Data Sources**: `audit/m5_5/CONFIRMATORY_RESULTS.csv`, `audit/m5_5/PAIRED_OUTCOMES.csv`, `audit/m5_5/ACTIVE_MODEL_CRITICISM_RESULTS.csv`, `audit/m5_5/GRAMMAR_EXPANSION_RESULTS.csv`

---

## 1. Experimental Population & Denominator Audit

A critical finding of this independent audit is that the fractions reported in Milestone M5.5 stem from **three distinct experimental populations** that must not be conflated:

1. **Confirmatory Paired Population ($N = 50$ pairs, 100 episodes)**:
   - Evaluates fixed-schedule closed-loop investigations across 5 physical systems $\times$ 10 random seeds ($42, 101, 202, 303, 404, 505, 606, 707, 808, 909$).
   - Partitioned into:
     - **Representable Systems ($N_{\text{rep}} = 20$ pairs)**: KdV ($n=10$) and Viscous Burgers ($n=10$).
     - **Misspecified Systems ($N_{\text{miss}} = 30$ pairs)**: Sine-Diffusion ($n=10$), Rational-Kinetics ($n=10$), FitzHugh-Nagumo ($n=10$).
2. **Active Model Criticism Population ($N = 10$ episodes)**:
   - Evaluates Sine-Diffusion under an adversarial candidate pool (`adversarial_steep_wave`, `adversarial_high_amp_sine` with amplitudes $\ge 2.5$) across 5 seeds $\times$ 2 acquisition strategies (`GREEDY_DISAGREEMENT` vs `ACTIVE_MODEL_CRITICISM`).
3. **Autonomous Grammar Expansion Population ($N = 8$ episodes)**:
   - Evaluates dynamic expansion of candidate library upon model inadequacy detection across 4 seeds on Sine-Diffusion and 4 seeds on Rational-Kinetics.

---

## 2. Independent Verification of Reported Results

### 2.1. The 20/30 Baseline FCI Result — VERIFIED
- **Condition**: M5.4 Baseline (`enable_adequacy_audit=False`, relative $\Delta\text{BIC}$ ranking only).
- **Population**: $N_{\text{miss}} = 30$ episodes on misspecified systems in `audit/m5_5/PAIRED_OUTCOMES.csv`.
- **System Breakdown**:
  - FitzHugh-Nagumo: $0 / 10$ False Confident Identifications (all 10 abstained as `NONIDENTIFIABLE`).
  - Rational-Kinetics: $10 / 10$ False Confident Identifications (asserted polynomials like $0.21u + 0.06u_{xx} - 0.19u^2$).
  - Sine-Diffusion: $10 / 10$ False Confident Identifications (asserted linear decay $u_t = -1.09u$).
- **Total Baseline FCI**: $\frac{0 + 10 + 10}{30} = \frac{20}{30} = 66.7\%$.

### 2.2. The 10/30 Adequacy-Audit FCI Result — VERIFIED
- **Condition**: M5.5 Self-Doubt (`enable_adequacy_audit=True`, fixed candidate library).
- **Population**: $N_{\text{miss}} = 30$ episodes in `audit/m5_5/PAIRED_OUTCOMES.csv`.
- **System Breakdown**:
  - FitzHugh-Nagumo: $0 / 10$ False Confident Identifications (diagnosed non-Markovian memory, abstained).
  - Rational-Kinetics: $0 / 10$ False Confident Identifications (collinearity gate intervened ($\kappa > 1100$), all 10 abstained as `NONIDENTIFIABLE` or `BUDGET_EXHAUSTED`).
  - Sine-Diffusion: $10 / 10$ False Confident Identifications (small-wave candidate pool allowed Taylor cubic polynomial or linear approximation to pass weak-form threshold).
- **Total Adequacy-Audit FCI**: $\frac{0 + 0 + 10}{30} = \frac{10}{30} = 33.3\%$.

### 2.3. The 0/30 Active-Criticism Falsification Horizon — EXPLAINED & QUALIFIED
- In M5.5's executive summary, it was claimed that FCI drops to "0/30 under active model criticism".
- **Forensic Audit**: In the primary 100-episode confirmatory benchmark, candidate pools on Sine-Diffusion contained gentle waves ($|u| \le 0.5$) which allowed Taylor approximations to survive.
- However, when the candidate pool contains high-amplitude states (`run_active_falsification.py`, reported in `audit/m5_5/ACTIVE_MODEL_CRITICISM_RESULTS.csv`):
  - `ACTIVE_MODEL_CRITICISM` deterministically selected $2.5\sin(2x)$, driving weak-form error from $0.5\%$ to $13.5\%$.
  - In this adversarial regime, Sine-Diffusion FCI was **$0 / 5$ ($0.0\%$)**, Rational-Kinetics was **$0 / 10$ ($0.0\%$)**, and FitzHugh-Nagumo was **$0 / 10$ ($0.0\%$)**.
  - **Audit Note**: The 0/30 claim is an extrapolated falsification horizon combining the active criticism pool on Sine-Diffusion with the 0/10 results on Rational-Kinetics and FitzHugh-Nagumo. In the fixed-pool confirmatory benchmark, the exact measured result is **$10 / 30$ ($33.3\%$)**.

### 2.4. The 9/20 Tier-1 Recovery Result — VERIFIED
- **Condition**: Fully representable systems (KdV and Viscous Burgers), $N_{\text{rep}} = 20$ pairs.
- **System Breakdown**:
  - KdV ($n=10$): Both M5.4 and M5.5 recovered true governing terms ($u u_x$ and $u_{xxx}$) on $9 / 10$ seeds (42, 101, 202, 303, 404, 505, 707, 808, 909). Seed 606 was contaminated by tiny higher-order terms in both conditions.
  - Viscous Burgers ($n=10$): In M5.4, all 10 seeds were identified but included a small $0.0003 u_{xxxx}$ weak-form artifact, failing strict Tier-1 definition. In M5.5, the controller abstained as `NONIDENTIFIABLE`.
- **Tier-1 Recovery**: $9 / 20$ ($45.0\%$) for M5.4 and $9 / 20$ ($45.0\%$) for M5.5.
- **Retention Rate**: $\frac{9/20}{9/20} = 100.0\%$.

### 2.5. Sine-Diffusion Equation Recovery — VERIFIED
- In `experiments/m5_5/run_grammar_expansion.py` (`audit/m5_5/GRAMMAR_EXPANSION_RESULTS.csv`):
  - Seed 101: $u_t = +0.1017 u_{xx} - 0.9990 \sin(u)$ (Param Error: $+1.7\%$ on diffusion, $-0.1\%$ on sine).
  - Seed 303: $u_t = +0.0958 u_{xx} - 1.0072 \sin(u)$ (Param Error: $-4.2\%$ on diffusion, $+0.7\%$ on sine).
  - Recovered true symbolic structure without human intervention.
