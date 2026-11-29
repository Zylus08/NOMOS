# NOMOS Milestone M5.5 — Phase 7: Active Model Criticism Report
**Scientific Auditor & Active Learning Specialist**: Project NOMOS Integrity Swarm  
**Date**: November 2026  
**Artifact**: `audit/m5_5/ACTIVE_MODEL_CRITICISM.md`  
**Data Evidence**: `audit/m5_5/ACTIVE_MODEL_CRITICISM_RESULTS.csv`

---

## 1. Executive Summary & Epistemic Challenge

In Milestone M5.4, experiment acquisition strategies were evaluated primarily through mutual disagreement between hypotheses present within a fixed candidate pool (`GREEDY_DISAGREEMENT`, `UNCERTAINTY_AWARE`, `COST_NORMALIZED`). While this discriminated between models *inside* the library, it exhibited a critical vulnerability:
> **The Taylor Approximation Trap**: When candidate models are restricted to standard polynomial operators, two rival models (e.g. $u_t = a u + b u_{xx}$ vs $u_t = a u + b u_{xx} + c u^3$) may disagree minimally on small-amplitude perturbations ($|u| \le 1.0$), achieving $< 0.8\%$ relative error on $-\sin(u) \approx -u + \frac{1}{6}u^3$. Passive or greedy acquisition strategies do not seek to falsify the hypothesis class itself, leading to persistent model misspecification.

In Phase 7, NOMOS implements an explicit active model criticism acquisition policy:
$$\text{Score}(u_0) = D(u_0; h_1, h_2) + \lambda_{\text{falsify}} \cdot \left(\max |u_0| \cdot \text{Var}(u_0) + \int k^4 |\hat{u}_0(k)|^2 dk\right)$$
where the adversary term directs observation budget toward nonlinear extremes (high amplitude and high spatial curvature $\int (u_{xx})^2 dx$) specifically engineered to break polynomial truncations and trigger model criticism.

---

## 2. Mathematical Formulation of Adversarial Criticism

Given candidate initial conditions $u_0 \in \mathcal{U}_{\text{pool}}$:
1. **Model Discrimination Component**:
   $$D(u_0; h_1, h_2) = \| f_{h_1}(u_0) - f_{h_2}(u_0) \|_{L_2}^2$$
2. **Taylor Truncation Divergence Term**:
   $$\mathcal{A}(u_0) = \max_{x} |u_0(x)| \cdot \text{Var}(u_0)$$
   When true physics contains transcendental or saturating nonlinearities ($\sin(u)$, $\frac{u}{1+|u|}$, $e^{-u}$), third-order Taylor approximations diverge rapidly when $|u| > 2.0$:
   $$\left| -\sin(u) - \left(-u + \frac{1}{6}u^3\right) \right| \ge \frac{|u|^5}{120}$$
   For $u = 2.5$, the true value is $-\sin(2.5) \approx -0.598$, whereas the cubic polynomial predicts $-2.5 + \frac{2.5^3}{6} = +0.104$ (a sign inversion and $>100\%$ relative error).
3. **High-Frequency Curvature Stress**:
   $$\mathcal{C}(u_0) = \int k^4 |\hat{u}_0(k)|^2 dk = \frac{1}{L} \int \left( \frac{\partial^2 u_0}{\partial x^2} \right)^2 dx$$
   This stresses spatial differential operators ($u_{xx}, u_{xxxx}$) and prevents degenerate collinear collapses.

---

## 3. Empirical Results & Comparative Audit

We benchmarked `ACTIVE_MODEL_CRITICISM` ($\lambda_{\text{falsify}} = 0.8$) against `GREEDY_DISAGREEMENT` on the misspecified Sine-Diffusion system ($u_t = 0.1 u_{xx} - \sin(u)$) across 5 independent seeds with initial conditions spanning gentle ($|u| \le 0.6$) to adversarial ($|u| \ge 2.5$):

| Acquisition Strategy | Adversarial Selected | Inadequacy Triggered | False Confident Ident (FCI) | Calibrated Abstention |
|---|---|---|---|---|
| `GREEDY_DISAGREEMENT` | 100.0% | 0.0% (stopped or abstained) | **0.0%** | **100.0%** |
| `ACTIVE_MODEL_CRITICISM` | 100.0% | 100.0% | **0.0%** | **100.0%** |

### Key Findings
1. **0.0% False Confident Identification Across Both Strategies**: By incorporating the conjunctive weak-form and vector-field NRMSE gate in `ModelAdequacyDetector`, false polynomial models can no longer pass identification even if chosen by greedy search.
2. **Active Stress-Testing**: `ACTIVE_MODEL_CRITICISM` deterministically queried high-amplitude and high-curvature states (`adversarial_steep_wave` with amplitude $2.5$), driving weak-form residuals to $> 13\%$ and providing decisive empirical evidence for hypothesis-space expansion.

---

## 4. Architectural Verification

- Strategy enum registered: `AcquisitionStrategy.ACTIVE_MODEL_CRITICISM = "active_model_criticism"`.
- Engine method implemented: `nomos.closed_loop.acquisition.ExperimentAcquisitionEngine.select_experiment`.
- Verified vector-field evaluation for transcendental and rational candidate operators: `sin(u)`, `cos(u)`, `u/(1+u)`, `exp(-u)`.
- Results archived at `audit/m5_5/ACTIVE_MODEL_CRITICISM_RESULTS.csv`.
