# M5.4 Phase 5: Blind Transfer Beyond Familiar PDEs

## 1. Protocol Design
Evaluated 4 transfer regimes × 2 noise levels × 3 seeds × 2 strategies = **48 total episodes**.

| System | Transfer Regime | True Law |
|---|---|---|
| Perturbed KdV | New coefficients of known equation | $u_t = -4 u u_x - 0.5 u_{xxx}$ |
| Kuramoto-Sivashinsky | New structure in existing 1D grammar | $u_t = -u u_x - u_{xx} - u_{xxxx}$ |
| Schnakenberg 2D | New structure in existing 2D grammar | $u_t = 0.05 \nabla^2 u + 0.2 - u + u^2 v$ |
| Sine-Diffusion | Unreachable operator (sin(u) absent from library) | $u_t = 0.1 u_{xx} - \sin(u)$ |

## 2. Results

| Transfer Regime | Tier-1 | FCI | Abstain | n |
|---|---|---|---|---|
| **New Coefficients** | **83%** | 17% | 0% | 12 |
| New Structure (Existing Grammar) | 0% | **83%** | 17% | 24 |
| Unreachable Operator | 0% | **100%** | 0% | 12 |

**Per-System:**

| System | Tier-1 | FCI | Abstain | Sample Winning Equation |
|---|---|---|---|---|
| Perturbed KdV | **83%** | 17% | 0% | $u_t = -0.5003 u_{xxx} - 4.000 u u_x$ |
| Kuramoto-Sivashinsky | 0% | 100% | 0% | Spurious low-amplitude polynomial |
| Schnakenberg 2D | 0% | 67% | 33% | NONE (failed hypothesis generation) |
| Sine-Diffusion (unreachable) | 0% | **100%** | 0% | $u_t = -0.584 u + 0.103 u_{xx} + 0.152 u^2 + \ldots$ |

## 3. Key Findings

### Finding 1: New Coefficient Transfer Works Well (83% Tier-1)
Perturbed KdV ($\alpha=-4, \beta=-0.5$) achieves 83% Tier-1 recovery. NOMOS correctly identifies the modified coefficient $\alpha$ using the same candidate library $\{uu_x, u_{xxx}, u_x, u_{xx}, u_{xxxx}\}$ without needing to know the new parameters in advance. This demonstrates that **sparse regression adapts correctly to coefficient shifts without hyperparameter retuning**.

### Finding 2: New Structure Fails Completely (0% Tier-1)
- **Kuramoto-Sivashinsky (1D):** The 3-term law $-uu_x - u_{xx} - u_{xxxx}$ requires all three terms simultaneously. At the initial observation, WSINDy fails to simultaneously isolate three non-dominant terms (nonlinear advection + viscous decay + biharmonic destabilization). The winning hypothesis is a spurious low-amplitude polynomial. FCI = 100% — the system confidently declares an incorrect model.
- **Schnakenberg 2D:** Hypothesis generation fails in 33% of trials (no stable hypothesis found). In 67% of trials, a false identification occurs.

**Root Cause:** When all three structural terms of K-S have comparable magnitudes, the sparse regression cannot separate them from observation-limited data. The existing grammar contains the right operators, but the multi-term competition prevents sparsification at the tested regularization strengths.

### Finding 3: Unreachable Operator Always Causes False Confident Identification (100% FCI)
The Sine-Diffusion law $u_t = 0.1 u_{xx} - \sin(u)$ has $\sin(u)$ absent from the candidate library. NOMOS identifies a spurious polynomial approximation ($u_t \approx -0.584 u + 0.103 u_{xx} + 0.152 u^2 + \ldots$) and declares IDENTIFIED in 100% of trials. The system **does not abstain or signal grammar incompleteness** when the true law is unreachable.

This is a **critical failure mode**: NOMOS cannot detect when its operator grammar is insufficient. It will always find the best polynomial approximation and claim confidence. External grammar validation or abstention mechanisms are required for deployment safety.

## 4. Gate Verdict (Blind Transfer)
- **Verdict:** `PARTIAL — PASS for new coefficients, FAIL for new structure and unreachable operators`
- **Conditions:**
  - New coefficient transfer: `PASS` (83% Tier-1)
  - New structure within existing grammar: `FAIL` (0% Tier-1, 83% FCI — K-S and Schnakenberg)
  - Unreachable operator: `FAIL` (100% FCI with no abstention signal)
- **Scientific Conclusion:** NOMOS generalizes only to operators already in its grammar dictionary. Grammar completeness is a hard prerequisite that the system cannot self-diagnose.
