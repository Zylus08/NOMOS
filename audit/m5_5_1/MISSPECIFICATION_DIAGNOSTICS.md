# NOMOS M5.5.1 Phase 6 Audit: Model-Misspecification Diagnostics & Residual Criticism

**Audit File**: `audit/m5_5_1/MISSPECIFICATION_DIAGNOSTICS.md`  
**Date**: 2026-11-29  
**Auditor**: Independent Scientific Reliability Auditor, Computational Physicist & Model Criticism Specialist  
**Data Reference**: `audit/m5_5_1/DIAGNOSTIC_CONFUSION_MATRIX.csv`  

---

## 1. Executive Summary & Audit Mandate

A robust autonomous scientist cannot treat all model failures identically. When a proposed differential equation fails to explain observations, the underlying pathology may stem from fundamentally different physical causes:
1. **Representable Physics**: The model space contains the true law, and observations are sufficiently excitable to identify it.
2. **Missing State Variable (Latent Non-Markovianity)**: The model assumes a scalar field $u(x,t)$, but the physical process is governed by a coupled multi-variable system $(u, v)$ where $v$ is hidden.
3. **Omitted Operator (Grammar Incompleteness)**: The physical state is fully observed, but the governing equation contains a nonlinear operator absent from the library.
4. **Unexcited Trajectory**: The experiment was conducted in an equilibrium or unperturbed regime where governing derivative terms vanish or degenerate into collinearity.

We audited the capability of NOMOS's `ModelAdequacyDetector` to disaggregate these four failure modes into distinct diagnostic classifications.

---

## 2. Empirical Confusion Matrix & Quantitative Metrics

The table below summarizes the quantitative diagnostic metrics computed across the four controlled physical benchmarks:

| Physical Scenario | Ground Truth Mechanism | Predicted Diagnosis | Recommended Action | Weak-Form Rel. Err | Spatial Autocorr ($r_s$) | Temporal Autocorr ($r_t$) | Condition Number ($\kappa$) | Correct Diagnosis? |
|---|---|---|---|---|---|---|---|---|
| **Viscous Burgers** | `REPRESENTABLE_VALID` | `MODEL_ADEQUATE` | `IDENTIFY` | **0.00249** | 0.993 | 0.963 | **6.08** | **YES (True)** |
| **FitzHugh-Nagumo** | `MISSING_STATE` | `MISSING_STATE_SUSPECTED` | `ABSTAIN` | **10.7079** | 0.871 | **0.872** ($>0.50$) | 218.24 | **YES (True)** |
| **Rational-Kinetics**| `OMITTED_OPERATOR` | `MODEL_INADEQUATE` | `ABSTAIN` | **0.03810** ($>0.025$) | -0.200 | 0.047 | 2.99 | **YES (True)** |
| **Flat Field** | `UNEXCITED_DATA` | `INSUFFICIENT_EXCITATION`| `REQUEST_MORE`| N/A | N/A | N/A | N/A | **YES (True)** |

---

## 3. Forensic Analysis of Diagnostic Separation Mechanisms

### 1. Representable Physics Separation (Check C)
In the representable Viscous Burgers benchmark, the discovered PDE achieves a weak-form relative residual of $0.00249$ ($0.25\%$). Because this residual is below the conservative numerical discretization tolerance ($\le 0.025$), it is recognized as an exact physical match, passing directly to `MODEL_ADEQUATE` and triggering `IDENTIFY`. The condition number of the design matrix is well-conditioned ($\kappa = 6.08 \ll 500$).

### 2. Missing Latent State Variable (Check B — Temporal Autocorrelation)
In the 2-component FitzHugh-Nagumo system where activator $u(x,t)$ is observed but inhibitor $v(x,t)$ is unobserved:
- Fitting an autonomous 1D PDE in $u$ yields massive projection failure on multi-field regimes (relative residual $> 1000\%$).
- Crucially, the residual error exhibits severe temporal memory:
  $$r_t(\text{lag-1}) = 0.8724 \gg 0.50$$
- This high temporal autocorrelation is the classical signature of non-Markovian memory induced by projecting a higher-dimensional phase space onto a lower-dimensional manifold (Mori-Zwanzig projection formalism).
- The detector correctly labels this as `MISSING_STATE_SUSPECTED`, distinguishing it from a simple missing spatial operator.

### 3. Omitted Nonlinear Operator (Check B & C — Spatial Inadequacy)
In Rational-Kinetics under a polynomial library:
- Because the denominator $(1+u)^{-1}$ cannot be exactly represented by low-order polynomials, the weak-form residual is $0.0381$, which exceeds the adequacy threshold $\epsilon = 0.0250$.
- Because both states are scalar and non-delay, temporal autocorrelation remains low ($r_t = 0.0467 \ll 0.50$), correctly ruling out missing state variables.
- The detector classifies this as `MODEL_INADEQUATE`, properly signaling that the spatial differential grammar itself must be expanded.

### 4. Unexcited Data Trajectory (Check 1 — Excitation Variance)
When initial conditions are unperturbed (e.g. flat field $u(x,0) \equiv 0$):
- Spatial and temporal variance is strictly zero ($\text{Var}(u) = 0.0 < 10^{-4}$).
- The detector intercepts this before wasting computation on PDE fitting, issuing `INSUFFICIENT_EXCITATION` with action `REQUEST_MORE_DATA`.

---

## 4. Scientific Certification Verdict

- **Diagnostic Disaggregation**: **100% (4/4) Success**. The detector reliably separates numerical equilibrium from missing state variables, grammar incompleteness, and genuine physical discovery.
- **Scientific Value**: Rather than treating abstention as a monolithic binary flag, NOMOS provides actionable epistemic feedback explaining *why* discovery was withheld.
