# Project NOMOS — Milestone M5.6.2 Adequacy Bypass Root Cause Analysis
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Target Code:** `nomos/closed_loop/model_adequacy.py` (lines 240–280)  

---

## 1. Code Architecture of the Historical Defect
In Milestone M5.5 (commit `3317e45`), `ModelAdequacyDetector` was introduced to detect model inadequacy and reject candidate models that did not satisfy epistemic criteria.

The historical implementation contained the following evaluation logic:
```python
# Check B: Spatial and Temporal Residual Whitening
has_spatial_structure = metrics.spatial_autocorr > self.max_spatial_autocorr
has_temporal_memory = abs(metrics.temporal_autocorr) > self.max_temporal_autocorr
is_whitened = (not has_spatial_structure) and (not has_temporal_memory)

# Check C: Weak-form and predictive goodness of fit
is_exact_match = (metrics.weak_form_rel_err <= 0.025)
effective_max_nrmse = self.max_nrmse + (noise_margin * 5.0)
is_low_error = (
    (metrics.weak_form_rel_err <= effective_max_weak_err)
    and (metrics.vector_field_nrmse <= effective_max_nrmse)
    and (metrics.val_mse <= 0.25)
)

is_adequate_fit = is_exact_match or (is_low_error and is_whitened)
```

---

## 2. Theoretical and Mathematical Flaw
The disjunction `is_exact_match or (is_low_error and is_whitened)` introduced an unconditional short-circuit:
1. Whenever the weak-form integral relative error on a single test function basis satisfied $\| b - G \xi \| / \| b \| \le 0.025$, the candidate was accepted as an exact physical law.
2. The check **completely bypassed** `is_whitened`. Even if the spatial residual had strong autocorrelation ($r_s = 0.455 > 0.35$, indicating an omitted spatial operator) or strong temporal memory ($r_t = 0.88 > 0.70$, indicating a latent unobserved state), the model was certified.
3. The check **completely bypassed** `vector_field_nrmse`. Even if out-of-sample vector field prediction error was $103\%$, the candidate was certified.

### Why Did Misspecified Models Achieve Low Weak-Form Error?
In weak-form discovery, the projection matrix $G_{i,j} = \int \phi_i \mathcal{D}_j u \, dx dt$ is evaluated against smooth test functions $\phi_i$. 
When a system exhibits smooth dynamics over short time windows, a high-order Taylor expansion (e.g. $u_{xx}, u_{xxx}, u_{xxxx}$) can overfit the localized test function projections, achieving a weak-form residual $\le 2.5\%$ while grossly failing to capture the global vector field and leaving coherent spatial structure in the pointwise residual field $u_t - \mathcal{N}(u)$.

---

## 3. The Two Documented False Identifications
1. **`m561_expo_303` (Sine-Gordon Diffusion):**
   - Ground truth: $u_t = 0.1 u_{xx} - \sin(u)$.
   - Recovered: $u_t = -0.6801 u_{xx} + 0.0265 u_{xxx} - 0.0023 u_{xxxx}$.
   - Weak error: $0.0147 \le 0.025$.
   - Spatial autocorrelation: $r_s = 0.455 > 0.35$ (clear spatial inadequacy).
   - Historical decision: `CCLI` (False Positive).

2. **Rational-Kinetics at $T=0.80$:**
   - Ground truth: $u_t = 0.05 u_{xx} + \frac{u}{1+u} - 0.5 u$.
   - Candidate proxy: Quadratic polynomial without rational saturation.
   - Weak error: $0.0128 \le 0.025$.
   - Vector field NRMSE: $1.031 > 0.50$ (103% prediction error).
   - Historical decision: `CCLI` (False Positive).

---

## 4. Remediation in M5.6.2
The bypass was completely eliminated:
- `is_adequate_fit = is_low_error and (is_whitened or at_numerical_floor)`
- `at_numerical_floor` requires BOTH `weak_form_rel_err <= 0.025` AND `vector_field_nrmse <= 0.05`.
- Both `weak_form_rel_err <= effective_max_weak_err` and `vector_field_nrmse <= effective_max_nrmse` are strictly mandatory for candidate acceptance.
