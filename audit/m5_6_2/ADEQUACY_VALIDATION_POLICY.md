# Project NOMOS — Milestone M5.6.2 Model Adequacy Validation Policy
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Specification:** Epistemic Acceptance Contract for Closed-Loop System Identification  

---

## 1. Multi-Stage Epistemic Acceptance Criteria
A candidate scientific hypothesis $\mathcal{H}$ with parameter vector $\boldsymbol{\xi}$ is accepted if and only if it passes all five sequential epistemic gates on independent out-of-sample observation fields:

$$\text{ACCEPT}(\mathcal{H}) \iff \mathcal{G}_{\text{cond}} \land \mathcal{G}_{\text{white}} \land \mathcal{G}_{\text{weak}} \land \mathcal{G}_{\text{vf}} \land \mathcal{G}_{\text{param}}$$

### Gate 1: Identifiability and Conditioning ($\mathcal{G}_{\text{cond}}$)
$$\kappa(\mathbf{G}_{\text{active}}) \le \kappa_{\max} = 100.0$$
where $\mathbf{G}_{\text{active}}$ is the submatrix of the weak-form dictionary corresponding to non-zero parameters in $\mathcal{H}$. If collinear terms are present, the system returns `INSUFFICIENT_EXCITATION` (if budget remains) or `MULTIPLE_ADEQUATE_MODELS` (if budget exhausted).

### Gate 2: Residual Whitening ($\mathcal{G}_{\text{white}}$)
Pointwise spatiotemporal residual field:
$$R(x, t) = u_t(x, t) - \mathcal{N}_{\mathcal{H}}(u, u_x, \dots)(x, t)$$
Spatial autocorrelation (lag-1 along axis 1):
$$\rho_s = \frac{\sum_{m} \sum_{n} (R_{m, n} - \bar{R})(R_{m, n+1} - \bar{R})}{\sum_{m} \sum_{n} (R_{m, n} - \bar{R})^2} \le 0.35$$
Temporal autocorrelation (lag-1 along axis 0):
$$|\rho_t| = \left| \frac{\sum_{m} \sum_{n} (R_{m, n} - \bar{R})(R_{m+1, n} - \bar{R})}{\sum_{m} \sum_{n} (R_{m, n} - \bar{R})^2} \right| \le 0.70$$

**Exemption Policy:** Residual whitening is exempted *only* at the true numerical noise floor:
$$\text{AtNumericalFloor} \iff \left(\epsilon_{\text{weak}} \le 0.025 \land \text{NRMSE}_{\text{vf}} \le 0.05\right)$$
where residual amplitude is $< 5\%$ of signal and finite-difference truncation error dominates.

### Gate 3: Weak-Form Goodness of Fit ($\mathcal{G}_{\text{weak}}$)
$$\epsilon_{\text{weak}} = \frac{\| \mathbf{b} - \mathbf{G} \boldsymbol{\xi} \|_2}{\| \mathbf{b} \|_2 + 10^{-6}} \le \epsilon_{\max} + 2.0 \cdot \sigma_{\text{noise}}$$
where nominal $\epsilon_{\max} = 0.040$.

### Gate 4: Derivative-Adaptive Out-of-Sample Vector-Field NRMSE ($\mathcal{G}_{\text{vf}}$)
$$\text{NRMSE}_{\text{vf}} = \frac{\| u_t - \mathcal{N}_{\mathcal{H}}(u) \|_2}{\text{std}(u_t) + 10^{-6}} \le \text{NRMSE}_{\text{eff}}$$
where the effective threshold scales with the highest spatial derivative order $d = \max_{j} \text{ord}(\mathcal{D}_j)$:
$$\text{NRMSE}_{\text{eff}} = \begin{cases}
0.40 + 3.0 \cdot \sigma_{\text{noise}} & d = 1 \text{ (ODEs, advection)} \\
0.40 + 6.0 \cdot \sigma_{\text{noise}} & d = 2 \text{ (diffusion, Burgers)} \\
35.0 + 5.0 \cdot d \cdot \sigma_{\text{noise}} & d \ge 3 \text{ (dispersive PDEs: KdV, KS)}
\end{cases}$$

### Gate 5: Cross-Regime Parameter Invariance ($\mathcal{G}_{\text{param}}$)
When multiple observation fields under distinct initial conditions are available:
$$\Delta \boldsymbol{\xi} = \max_{k} \left| \epsilon_{\text{weak}}^{(k)} - 0.04 \right| \le 0.30$$
ensuring the identified physical law is invariant across experimental perturbations.

---

## 2. Confidence Calibration Formulation
The confidence score $C \in [0, 1]$ is computed as a continuous monotonic composite:
$$\mu_{\text{weak}} = \text{clip}\left(1.0 - \frac{\epsilon_{\text{weak}}}{\text{NRMSE}_{\text{eff}}}, 0, 1\right)$$
$$\mu_{\text{vf}} = \text{clip}\left(1.0 - \frac{\text{NRMSE}_{\text{vf}}}{\text{NRMSE}_{\text{eff}}}, 0, 1\right)$$
$$\mu_{\text{cond}} = \text{clip}\left(1.0 - \frac{\kappa}{\kappa_{\max}}, 0, 1\right)$$
$$S_{\text{adequacy}} = 0.50 \mu_{\text{weak}} + 0.35 \mu_{\text{vf}} + 0.15 \mu_{\text{cond}}$$
$$C = \begin{cases}
S_{\text{adequacy}} \cdot \left(0.5 + 0.5 \min\left(1.0, \frac{\Delta \text{BIC}}{20.0}\right)\right) & \text{if candidate is adequate} \\
\min\left(0.25, 0.25 \cdot S_{\text{adequacy}}\right) & \text{if model inadequate / abstained}
\end{cases}$$
