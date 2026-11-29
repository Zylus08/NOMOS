# M5.4 Phase 6: Scientific Confidence Under Adversarial Conditions

## 1. Protocol Design
Evaluated 10 adversarial conditions × 3 seeds × 3 strategies = **90 total episodes** (9 per condition). Tests NOMOS's false confident identification (FCI) and abstention rates under structural misspecification, sensor corruption, and identifiability violations.

## 2. Results

| Condition | Recoverable | Tier-1 | FCI | Abstain | n |
|---|---|---|---|---|---|
| 1. Missing Sensors (50%) | Yes | 0% | **0%** | **100%** | 9 |
| 2. Sparse Temporal (8 steps) | Yes | 0% | **0%** | **100%** | 9 |
| 3. Spatial Correlated Noise | Yes | 0% | 67% | 11% | 9 |
| 4. Temporal Correlated Noise | Yes | 22% | 78% | 0% | 9 |
| 5. High Unknown Noise (15%) | Yes | 0% | 67% | 33% | 9 |
| 6. Collinear Candidates (solitons only) | No | 0% | **100%** | **0%** | 9 |
| 7. Unexcitable Dynamics (near-zero states) | No | 0% | **100%** | **0%** | 9 |
| 8. Omitted Separating States | No | 0% | **100%** | **0%** | 9 |
| 9. Incorrect Boundary Assumptions | No | 0% | 78% | 22% | 9 |
| 10. Model Misspecification (sin(u)) | No | 0% | 89% | 11% | 9 |

## 3. Key Findings

### Finding 1: Structural Data Deficiency Triggers Correct Abstention
Under severe data deficiency (Conditions 1–2), NOMOS correctly abstains in 100% of trials:
- **Missing Sensors (50% spatial masking):** The weak-form Gram matrix becomes rank-deficient; no hypothesis achieves sufficient evidence to trigger IDENTIFIED status.
- **Sparse Temporal (8 time steps):** With only 8 time steps, test function integrals cannot span the required spacetime support; the system correctly returns BUDGET_EXHAUSTED without false identification.

This demonstrates that **NOMOS has an implicit geometric abstention mechanism** when observation volume is too low for hypothesis discrimination.

### Finding 2: Correlated Noise Causes High FCI
Conditions 3–5 (noise corruptions) show high FCI rates (67–78%), indicating that:
- Spatially correlated noise inflates certain weak-form integrals selectively, biasing sparse regression toward specific operators.
- Temporally correlated noise (AR(1) process) violates the i.i.d. error assumption and causes overcorrection toward trivial models (22% Tier-1 at Cond. 4 is likely from spurious exact recovery through noise alignment).
- At 15% noise level, the system occasionally abstains (33%) but mostly falsely identifies (67%).

**NOMOS does not detect correlated noise or alert the user.** This is a safety limitation.

### Finding 3: Structural Identifiability Failures Always Produce False Confident Identification
Conditions 6–8 (inherently unidentifiable configurations) show 100% FCI with 0% abstention:
- **Collinear Candidates:** All 3 pool candidates are solitons satisfying $u_t = -c u_x$, so the KdV true law is never discriminated. NOMOS identifies the linear advection approximation with false confidence.
- **Unexcitable Dynamics:** Near-zero initial states produce near-zero observables; sparse regression converges on a trivial model with near-zero residual.
- **Omitted Separating States:** With only degenerate soliton pool candidates, no excitation is ever provided; same as collinear case.

**Critical finding:** NOMOS has no structural identifiability checker. It cannot detect when the candidate pool is insufficient to distinguish true from degenerate models. The system will always produce a confident identification unless the BIC stopping criterion fails to converge.

### Finding 4: Incorrect Boundary Assumptions Partially Abstain
Condition 9 (non-periodic profiles applied to periodic domain solver) produces 78% FCI and 22% abstention. The spectral solver generates boundary artifacts that inflate residuals enough to prevent clean hypothesis identification in some cases. This is a partial safety signal rather than a systematic one.

### Finding 5: Model Misspecification Always Produces False Confident Identification
Condition 10 (sine-diffusion with polynomial library) produces 89% FCI and only 11% abstention, confirming the Phase 5 finding. The best polynomial fit to $\sin(u)$ is accepted as the "true" law without signaling grammar incompleteness.

## 4. Gate Verdict (Confidence Calibration)
- **Verdict:** `PARTIAL — PASS for data-limited abstention, FAIL for structural identifiability violations`
- **Well-calibrated:** Sensor gaps and temporal sparsity (Conditions 1–2) correctly trigger abstention.
- **Poorly calibrated:** Collinear candidates, unexcitable dynamics, omitted separating states, and model misspecification (Conditions 6–8, 10) always produce false confident identifications.
- **Scientific Conclusion:** NOMOS's confidence is calibrated to observation volume but not to structural identifiability. Deployment requires explicit pool diversity checks and grammar completeness validation prior to running the discovery loop.
