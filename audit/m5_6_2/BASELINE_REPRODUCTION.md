# Project NOMOS — Milestone M5.6.2 Baseline Defect Reproduction
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Script:** `experiments/m5_6_2/reproduce_defects.py`  
**Target Commit:** `33e3995fc937d42cfed5bd5526a0eddcae039bdc`  

---

## 1. Defect Reproduction Methodology
Prior to modifying repository source code, an executable defect test script (`experiments/m5_6_2/reproduce_defects.py`) was executed to confirm the live existence of all four reported defects under the starting commit.

---

## 2. Empirical Findings

### Defect 1: False Confident Acceptance in `m561_expo_303`
- **System:** Sine-Gordon Diffusion ($u_t = 0.1 u_{xx} - \sin(u)$)
- **Library:** `["u_xx", "u", "u^2", "u^3", "u*u_x"]` (inadequate library; $\sin(u)$ absent)
- **Grammar Expansion Result:** Added Taylor polynomial $u_t = -0.6801 u_{xx} + 0.0265 u_{xxx} - 0.0023 u_{xxxx}$ (`origin = "expanded_grammar_thresh_0.08_iter1"`)
- **Observed Metrics:**
  - Weak-form relative error: $0.0147 \le 0.025$ (`is_exact_match = True`)
  - Spatial autocorrelation $r_s$: $0.4552 > 0.35$ (severe un-whitened spatial coherence)
  - Vector-field NRMSE: $0.5361 > 0.50$
- **Failure Mode:** Because `weak_form_rel_err <= 0.025`, `is_exact_match` evaluated to `True`, completely bypassing the failed spatial autocorrelation and high NRMSE checks. The model was falsely certified as `CCLI` under seed 303.

### Defect 2: False Confident Acceptance in Rational-Kinetics at $T=0.80$
- **System:** Rational Kinetics ($u_t = 0.05 u_{xx} + \frac{u}{1+u} - 0.5 u$)
- **Candidate Model:** Polynomial approximation without saturating denominator
- **Observed Metrics:**
  - Weak-form relative error: $0.0128 \le 0.025$ (`is_exact_match = True`)
  - Vector-field NRMSE: $1.0312 > 0.50$
  - Temporal autocorrelation $r_t$: $0.8814 > 0.70$
- **Failure Mode:** `is_exact_match` declared the candidate an exact physical law, ignoring 103% vector-field error and strong non-Markovian residual autocorrelation.

### Defect 3: Constant Zero Confidence Scores
- **Inspection:** `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv`
- **Recorded Values:** 80/80 rows contained `confidence_score = 0.0`.
- **Root Cause:** In `controller.py:161` and `run_authoritative_benchmark.py:324`, `last_meta.get("confidence_score")` was queried, but `audit_portfolio` nested the report under `last_meta["adequacy_report"]`. Additionally, `ModelAdequacyReport` assigned constant placeholder floats (0.0 or 0.1) rather than a continuous evidence-proportional score.

### Defect 4: Porous Medium Explicit Euler Blow-Up
- **Discretization:** Forward Euler with $dx = 2\pi / 64 \approx 0.09817$, $dt = 0.5 / 29 \approx 0.01724$.
- **CFL Limit for Porous Medium:** $\Delta t_{\text{max}} \le \frac{1}{2} \frac{\Delta x^2}{\max(u)} \approx \frac{0.00963}{2 \times 4.0} \approx 0.00120$ s.
- **Operating Ratio:** The simulation ran at $\frac{0.01724}{0.00120} \approx 14.3\times$ the linear parabolic stability limit.
- **Observed State:** At step 29, $\max |u| = 1.455 \times 10^{33}$, triggering `status = NUMERICAL_INVALIDITY` across 10/10 seeds in M5.6.1.

---

## 3. Reproduction Conclusion
All four defects were confirmed to be real, active implementation failures in commit `33e3995fc937d42cfed5bd5526a0eddcae039bdc`.
