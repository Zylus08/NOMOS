# M5.5 Phase 1: Mathematical Foundations of Scientific Model Adequacy

## 1. Relative Selection vs. Absolute Criticism

Statistical model selection in scientific discovery traditionally solves the *relative* optimization problem:
$$\mathcal{M}^* = \arg\min_{\mathcal{M} \in \mathcal{H}} \mathcal{S}(\mathcal{M} \mid \mathcal{D})$$
where $\mathcal{S}$ is an information criterion such as $\text{BIC}(\mathcal{M}) = -2 \ln \mathcal{L}(\mathcal{M}) + k \ln N$ or an out-of-sample prediction error.
However, relative selection operates under the **closed-world assumption**: $\mathcal{M}_\text{true} \in \mathcal{H}$.

When $\mathcal{M}_\text{true} \notin \mathcal{H}$ (open-world scientific discovery), relative selection is dangerously misleading. The minimizer $\mathcal{M}^*$ may be asymptotically selected with probability 1 by BIC, despite having severe systematic discrepancies from the physical data-generating process.

**Milestone M5.5** decouples model selection into a two-stage epistemic decision:
1. **Model Comparison (Ranking):** Which hypothesis $\mathcal{M}_i \in \mathcal{H}$ is most supported relative to competitors?
2. **Model Criticism (Adequacy):** Does the leading hypothesis $\mathcal{M}^*$ pass absolute goodness-of-fit and physical consistency tests against independent data $\mathcal{D}_\text{val}$?

$$\text{Decision}(\mathcal{M}^*) = \begin{cases}
\text{IDENTIFY}, & \text{if } \text{Adequate}(\mathcal{M}^*, \mathcal{D}_\text{val}) \land \text{Separated}(\mathcal{M}^*, \mathcal{H} \setminus \{\mathcal{M}^*\}) \\
\text{REPORT\_MULTIPLE}, & \text{if } \text{Adequate}(\mathcal{M}^*, \mathcal{D}_\text{val}) \land \neg\text{Separated}(\mathcal{M}^*, \mathcal{H} \setminus \{\mathcal{M}^*\}) \\
\text{ABSTAIN\_INADEQUATE}, & \text{if } \neg\text{Adequate}(\mathcal{M}^*, \mathcal{D}_\text{val})
\end{cases}$$

---

## 2. The Multi-Tier Model Adequacy Battery

An absolute model-adequacy test must probe multiple independent failure modes of a proposed PDE $\partial_t u = \mathcal{N}(u, u_x, \dots)$.

### Diagnostic 1: Normalized Held-Out Vector-Field Error (VFE)
Given an independent trajectory $u_\text{val}(x, t)$ not used for parameter estimation, evaluate the predicted time derivative $\hat{u}_t = \mathcal{N}_{\hat{\theta}}(u_\text{val})$ against numerical time derivative $u_t$:
$$\text{NRMSE}_\text{field} = \frac{\| \hat{u}_t - u_t \|_2}{\| u_t \|_2 + \epsilon}$$
- **Pass Threshold:** $\text{NRMSE}_\text{field} \le \tau_\text{field}(\sigma_\text{noise})$. Under 5% noise, an adequate model must achieve $\text{NRMSE} \le 0.25$. If $\text{NRMSE} > 0.40$, the model is flagged as inadequate.

### Diagnostic 2: Short-Horizon Integration Residual (Rollout Fidelity)
Weak-form and differential regression can fit local derivatives while yielding catastrophic numerical blow-ups or runaway dissipation when integrated forward in time.
Integrate $\partial_t \hat{u} = \mathcal{N}_{\hat{\theta}}(\hat{u})$ from $t=0$ to $T_\text{rollout}$ using a stable pseudo-spectral or Runge-Kutta integrator:
$$\mathcal{E}_\text{rollout} = \frac{\max_{t \in [0, T_\text{rollout}]} \| \hat{u}(\cdot, t) - u_\text{val}(\cdot, t) \|_{L_2}}{\max_{t} \| u_\text{val}(\cdot, t) \|_{L_2} + \epsilon}$$
- **Blow-up / Instability Guard:** If $\mathcal{E}_\text{rollout} = \text{NaN}, \infty$ or exceeds 1.5, classify as `NUMERICAL_INVALIDITY` or `MODEL_INADEQUATE`.

### Diagnostic 3: Residual Spatial Autocorrelation (Whitening Test)
If the model has captured the true governing operators, the residuals $r(x, t) = u_t(x, t) - \hat{u}_t(x, t)$ must resemble spatially white noise.
If a spatial operator is omitted (e.g., $u_{xx}$ or $\sin(u)$ missing), the residuals contain coherent spatial structure.
We evaluate spatial lag-1 autocorrelation:
$$\rho_\text{spatial} = \frac{\sum_{t} \sum_{i=1}^{N_x-1} r(x_i, t) r(x_{i+1}, t)}{\sum_{t} \sum_{i=1}^{N_x} r(x_i, t)^2}$$
- Under i.i.d. noise, $\mathbb{E}[\rho_\text{spatial}] \approx 0$ with variance $\mathcal{O}(1 / (N_x N_t))$.
- **Inadequacy Criterion:** $|\rho_\text{spatial}| > 0.35$ indicates omitted spatial structure (e.g., missing spatial derivative or non-local operator).

### Diagnostic 4: Residual Temporal Autocorrelation (Markovian Consistency Test)
If an unobserved state variable $v$ couples to $u$ (e.g. FitzHugh-Nagumo $u_t = \dots - v$, but only $u$ is observed), projection onto an autonomous law in $u$ alone results in memory effects:
$$u_t(t) = g(u(t)) + \int_0^t K(t-s) u(s) \, ds + \eta(t)$$
Residuals from any memoryless model in $u$ will exhibit strong temporal autocorrelation across successive time steps:
$$\rho_\text{temporal} = \frac{\sum_{x} \sum_{k=1}^{N_t-1} r(x, t_k) r(x, t_{k+1})}{\sum_{x} \sum_{k=1}^{N_t} r(x, t_k)^2}$$
- **Missing-State Diagnostic:** If $|\rho_\text{temporal}| > 0.45$ while measurement noise is white, classify failure as `MISSING_STATE_SUSPECTED`.

### Diagnostic 5: Multi-Regime Parameter Instability
When a model is misspecified, fitting its parameters on Regime 1 ($u_0^{(1)}$) yields effective parameters $\hat{\theta}^{(1)}$, while fitting on Regime 2 ($u_0^{(2)}$) yields $\hat{\theta}^{(2)} \ne \hat{\theta}^{(1)}$ because the projection of omitted terms varies with the excitation trajectory:
$$\Delta_\text{param} = \frac{\| \hat{\theta}^{(1)} - \hat{\theta}^{(2)} \|_2}{\| \hat{\theta}^{(1)} \|_2 + \| \hat{\theta}^{(2)} \|_2 + \epsilon}$$
- **Parameter Inadequacy Criterion:** If $\Delta_\text{param} > 0.50$ across disjoint observation regimes, the candidate model is an empirical fit rather than an invariant physical law.

### Diagnostic 6: Excitation Energy & Condition Audit
If the dynamical trajectory is degenerate (constant state, zero amplitude, or spatial flatline):
$$\text{Var}_x(u) < \epsilon_\text{exc} \quad \text{or} \quad \kappa(\Theta) > \kappa_\text{max}$$
The model cannot be certified as adequate because the data manifold does not probe the operator space.
- Classify as `INSUFFICIENT_EXCITATION`.

---

## 3. Epistemic Decision Architecture

```
                    Candidate Portfolio + Validation Trajectories
                                       │
                                       ▼
                     [Stage 1: Excitation & Rank Audit]
                                       │
                    ┌──────────────────┴──────────────────┐
             Low Excitation                         Sufficient Excitation
                    │                                     │
                    ▼                                     ▼
        INSUFFICIENT_EXCITATION                  Get Best Hypothesis M*
                                                          │
                                                          ▼
                                            [Stage 2: Absolute Criticism]
                                            - Vector Field NRMSE
                                            - Short-Horizon Rollout
                                            - Spatial Whitening (rho_s)
                                            - Temporal Memory (rho_t)
                                            - Multi-Regime Stability
                                                          │
                    ┌─────────────────────────────────────┴─────────────────────────────────────┐
           All Tests Pass                                                              Any Test Fails
                    │                                                                           │
                    ▼                                                                           ▼
      [Stage 3: Relative Separation]                                                Analyze Failure Signature
                    │                                                                           │
          ┌─────────┴─────────┐                                              ┌──────────────────┼──────────────────┐
     Delta BIC >= 10     Delta BIC < 10                                 rho_t > 0.45      rho_s > 0.35      Rollout Diverges
          │                   │                                              │                  │                  │
          ▼                   ▼                                              ▼                  ▼                  ▼
      IDENTIFIED     MULTIPLE_ADEQUATE                               MISSING_STATE       GRAMMAR_INCOMPLETE   NUMERICAL_FAILURE
```

This theoretical framework directly targets the vulnerabilities identified in M5.4 without leaking simulator identity or parameters.
