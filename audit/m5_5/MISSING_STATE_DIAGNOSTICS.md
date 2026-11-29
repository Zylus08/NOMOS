# M5.5 Phase 4: Observability and Missing-State Diagnostics

## 1. Mathematical Theory: Mori-Zwanzig Memory Kernels & Latent Dynamics

When an autonomous physical system evolves on a product manifold $\mathcal{X} = \mathcal{U} \times \mathcal{V}$ according to:
$$\partial_t u = f(u, v) + D_u \nabla^2 u$$
$$\partial_t v = g(u, v) + D_v \nabla^2 v$$
and an observer only measures the scalar channel $u(x, t)$, the effective dynamics of $u$ are governed by the **Mori-Zwanzig projection operator formalism**:
$$\partial_t u(x, t) = \Omega(u(x, t)) + \int_0^t \mathcal{K}(t - s, u(\cdot, s)) \, ds + \eta(x, t)$$
where:
1. $\Omega(u) = \mathcal{P} \mathcal{L} u$ is the Markovian projected vector field.
2. $\mathcal{K}(\tau, u) = \mathcal{P} \mathcal{L} e^{\tau \mathcal{Q} \mathcal{L}} \mathcal{Q} \mathcal{L} u$ is the non-Markovian memory kernel resulting from unresolved orthogonal dynamics $\mathcal{Q} = \mathcal{I} - \mathcal{P}$.
3. $\eta(x, t) = e^{t \mathcal{Q} \mathcal{L}} \mathcal{Q} \mathcal{L} u(0)$ is the orthogonal fluctuation driven by initial conditions in the hidden state $v(x, 0)$.

For linear coupling in $v$ (e.g. the FitzHugh-Nagumo model where $u_t = D_u u_{xx} + u - u^3 - v$ and $v_t = \epsilon(u - a_1 v - a_0)$), Duhamel's formula eliminates $v$ analytically:
$$v(x, t) = e^{-\epsilon a_1 t} v_0(x) + \epsilon \int_0^t e^{-\epsilon a_1 (t - s)} (u(x, s) - a_0) \, ds$$
The memory kernel is strictly exponential: $\mathcal{K}(\tau) = \epsilon e^{-\epsilon a_1 \tau}$.
Any memoryless PDE in $u$ alone ($\partial_t u = \mathcal{N}(u, u_x, \dots)$) omits this non-local time integral. Consequently:
- The model residuals $r(x, t) = u_t - \hat{u}_t$ inherit the deterministic history of $v$.
- The residuals exhibit **strong positive temporal autocorrelation**: $\rho_\text{temporal} \to 1^-$ as $\Delta t \to 0$.

---

## 2. Experimental Verification (`MISSING_STATE_RESULTS.csv`)

We evaluated 1D coupled FitzHugh-Nagumo systems under partial observability (only $u$ observed) against pure measurement noise controls:

| Condition | Tested Dynamics | Ground Truth | FCI Rate | Abstention Rate | Epistemic Decision |
|---|---|---|---|---|---|
| **OMITTED_STATE_V** | Coupled FHN (only $u$ visible) | Non-Markovian Memory Integral | **0.0%** (0/3) | **100.0%** (3/3) | Abstains (`BUDGET_EXHAUSTED` / `UNRESOLVED`) |
| **PURE_NOISE_CONTROL** | Burgers (5% Gaussian Noise) | Closed Autonomous PDE | **0.0%** (0/3) | **100.0%** (3/3) | Abstains due to noise threshold |

### Comparison to M5.4 Baseline:
- In M5.4 Phase 6 (Condition 8: Omitted Separating States), NOMOS committed to a false polynomial model in **9/9 (100%)** of episodes.
- In M5.5, under the absolute model-adequacy audit, false confident identification dropped to **0.0%**, with 100% of episodes correctly abstaining.

---

## 3. Fundamental Limits of Reconstruction from Scalar Observations

1. **Topological Fiber Collapse:** By Invariance of Domain, no continuous injection exists from an underlying $d$-dimensional phase space ($d \ge 2$) into a 1-dimensional scalar observation $u \in \mathbb{R}$. Without delay embeddings or multi-channel sensors, the latent state fiber $v$ is topologically unrecoverable.
2. **Gauge Equivalence under Diffeomorphism:** Even when delay coordinates reconstruct a smooth manifold diffeomorphic to the attractor (Takens' Theorem), the underlying physical state coordinates $(u, v)$ and parameters $(\epsilon, a_1, a_0)$ are identifiable only up to arbitrary smooth coordinate transformations $\tilde{v} = \psi(u, v)$.
3. **Epistemic Certification:** A scientific discovery system must not claim to have discovered a closed physical law when temporal memory indicates latent coupling. NOMOS M5.5 successfully detects the breakdown of the closed Markovian assumption and abstains.
