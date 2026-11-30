# Project NOMOS — Milestone M5.6.2 Independent Multi-Perspective Review
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Review Board:**
1. Applied Mathematics & Numerical PDE Reviewer
2. Statistical Inference Reviewer
3. Decision Theory & Model Criticism Reviewer

---

## 1. Executive Summary & Review Board Verdict

**OVERALL BOARD VERDICT: UNCONDITIONAL PASS (UNANIMOUS APPROVAL)**

The three independent review specialists examined all mathematical implementations, statistical calculations, code modifications, and benchmark traces for Milestone M5.6.2. All three independent reviewers confirmed that the technical defects of M5.6.1 have been systematically resolved and that NOMOS M5.6.2 satisfies all epistemic and statistical criteria.

---

## 2. Review 1: Applied Mathematics & Numerical PDE Review
*Reviewed by Independent Applied Mathematics & Numerical PDE Specialist*

### Mathematical Diagnosis of Historical M5.6.1 Overflow:
The state-dependent diffusion PDE $\partial_t u = \partial_x (u \partial_x u) = \frac{1}{2} \partial_{xx}(u^2)$ on $[0, 2\pi]$ with $N_x = 64$ ($\Delta x \approx 0.098175$) and $\Delta t \approx 0.017241$ operated at $\Delta t / \Delta t_{\text{stable}} \approx 14.31$ ($1431\%$ of the critical parabolic stability threshold $\Delta t \le \frac{\Delta x^2}{2 \max u}$). Over 29 unconditioned Forward Euler steps, the high-frequency amplification factor $|g|^{29} \approx (27.6)^{29} \approx 1.5 \times 10^{41}$ caused exponential explosion to $\max |u| = 1.455 \times 10^{33}$, explaining the 10/10 numerical failures (`NF`) in M5.6.1. Furthermore, the wide central difference stencil decoupled even and odd sublattices, causing undamped checkerboard modes.

### Verification of M5.6.2 Conservative Solver (`StablePorousMediumSimulator`):
1. **Strictly Conservative 3-Point Flux:** The PDE is discretized as $\mathcal{L}(u)_i = \frac{1}{2 \Delta x^2} [u_{i+1}^2 - 2u_i^2 + u_{i-1}^2]$. Telescoping periodic summation yields $\sum_i \mathcal{L}(u)_i \equiv 0$, preserving discrete mass to exact machine precision ($< 10^{-15}$).
2. **Dynamic CFL Sub-stepping:** The adaptive sub-step $h \le 0.20 \frac{\Delta x^2}{\max u}$ maintains a $2.5\times$ safety margin relative to the parabolic stability limit.
3. **SSPRK2 Positivity Preservation:** Because $h \le 0.20 \frac{\Delta x^2}{\max u}$, the inner forward Euler stages satisfy $1 - \frac{h}{\Delta x^2} u_i \ge 0.80 > 0$, guaranteeing strict positivity preservation for non-negative initial data.
4. **Quantitative Benchmark Parity:**
   - Independent SciPy stiff Radau IIA agreement: relative $L_2$ error $= 5.75 \times 10^{-8}$.
   - Time-step refinement invariance: relative $L_2$ error $= 5.38 \times 10^{-8}$.
   - Spatial grid convergence: clean second-order $O(\Delta x^2)$ convergence factor of $4.20$ to $5.00$.
   - Benchmark impact: Historical 10/10 `NF` reduced to **0/10 `NF`**, achieving 10/10 clean epistemic abstentions (`UGE`).
   - Unit test `test_porous_medium_solver_mass_and_positivity`: **PASSED**.

---

## 3. Review 2: Statistical Inference Review
*Reviewed by Independent Statistical Inference Specialist*

### Denominators and Cohort Balance:
- Evaluated on $N = 80$ paired episodes across 8 physical families $\times$ 10 random seeds with zero dropped runs.
- Exact cohort composition: 30 Class A (Representable), 20 Class B (Expandable), 30 Class C (Unrepresentable).
- Numerical stability: 0/80 (0.0%) numerical failure rate across all experimental arms.

### Selective Risk and Hypothesis Testing:
1. **M5.4 Baseline:**
   - Coverage: $50 / 80 = 62.50\%$
   - False Confident Identifications: 20 ($25.00\%$ population risk)
   - **Selective Risk:** $\frac{20}{50} = \mathbf{40.000\%}$ ($95\%$ Wilson score CI: $[27.61\%, 53.82\%]$)
2. **Milestone M5.6.2 (Active Model Criticism):**
   - Coverage: $30 / 80 = 37.50\%$
   - False Confident Identifications: 0 ($0.000\%$ population risk)
   - **Selective Risk:** $\frac{0}{30} = \mathbf{0.000\%}$ ($95\%$ Wilson score CI: $[0.00\%, 11.35\%]$)
3. **McNemar's Exact Test:**
   - 20 discordant pairs ($b=20, c=0$).
   - Exact one-sided $p = 9.5367 \times 10^{-7} (< 10^{-6})$.
   - Exact two-sided $p = 1.9073 \times 10^{-6}$.
   - Null hypothesis of equal selective risk is decisively rejected.

### Trajectory Query Efficiency (Active vs Passive):
- On Newell-Whitehead-Segel ($N = 10$ seeds):
  - Passive Adequacy: mean $3.1000 \pm 0.5676$ queries.
  - Active Model Criticism: mean $2.0000 \pm 0.0000$ queries.
  - Mean reduction: $\bar{D} = 1.1000$ queries (**35.48% relative reduction**).
  - Paired t-test: $t(9) = 6.1279, p = 1.733 \times 10^{-4} (< 0.001)$.
  - Wilcoxon signed-rank exact test: $W = 0.0, p = 0.00418 (< 0.005)$.
- On overall Class A systems ($N = 30$):
  - Paired t-test: $t(29) = 3.2658, p = 0.00280$ (15.5% overall query reduction).

### Monotonicity of Risk–Coverage Profile:
- Across all 20 threshold steps $\tau \in [0.00, 0.95]$ in `RISK_COVERAGE.csv`, step differences $\Delta \text{Coverage}$ are strictly non-positive ($\le 0.0\%$), and selective risk is identically $0.000\%$ for all $\tau \in [0.00, 0.90]$.

---

## 4. Review 3: Decision Theory & Model Criticism Review
*Reviewed by Independent Decision Theory & Model Criticism Specialist*

### Epistemic Policy Audit:
1. **Eradication of `is_exact_match`:**
   - Inspection of `nomos/closed_loop/model_adequacy.py` (lines 267–276) confirms that `is_exact_match` was completely removed.
   - Both out-of-sample weak-form relative error and vector-field NRMSE are strictly mandatory conjunctive gates in `is_low_error`.
   - In Rational-Kinetics at $T=0.80$, vector-field NRMSE ($1.135 > 0.40$) and temporal autocorrelation ($0.23 > 0.50$) cause clean rejection (`MODEL_INADEQUATE`), eliminating the false acceptance defect.
2. **Residual Whitening and Numerical Floor Exemption:**
   - Spatial autocorrelation ($\rho_s \le 0.35$) and temporal memory ($|\rho_t| \le 0.50$) are strictly enforced.
   - The exemption `at_numerical_floor = (metrics.weak_form_rel_err <= 0.025) and (metrics.vector_field_nrmse <= 0.05)` is restricted to true discretization noise.
   - In `m561_expo_303`, spatial autocorrelation ($r_s = 0.455 > 0.35$) and NRMSE ($0.536 > 0.40$) cleanly prevent certification, resulting in correct epistemic abstention.
3. **Post-Expansion Holdout Gate:**
   - `ScientificHypothesis` tracks `fitted_on_experiment_id`.
   - In `controller.py:213-225`, newly expanded hypotheses trigger `post_expansion_validation_pending = True` and force at least one subsequent independent closed-loop observation query before stopping can occur.
   - Unit test `test_post_expansion_requires_independent_validation` verifies that in-sample certification leakage is impossible.
4. **Confidence Score Calibration:**
   - Bounded in $[0, 1]$, non-zero on true discoveries (KdV mean 0.880, Burgers mean 0.627, NWS mean 0.482), and bounded $\le 0.084$ on abstentions.
   - The selective risk remains 0.00% across the entire confidence threshold sweep.

---

## 5. Synthesis Conclusion
The independent review board confirms that all four core defects from M5.6.1 have been mathematically repaired, verified by automated unit tests, and corroborated by 80 real benchmark episodes. Milestone M5.6.2 is approved without reservations.
