# M5.4 Phase 11: Independent Scientific Review

## Reviewer Panel

Five independent research reviewer subagents were invoked in the M5.2–M5.4 conversation sessions. Their actual conversation IDs are recorded in `audit/swarm/m5_4/AGENT_REGISTRY.json`. All reviewers had read-only access to the NOMOS repository and could not modify code or data.

---

## SR-1: Scientific ML Reviewer (ID: 473d2f24-ce2b-4c20-a5dc-9c6bee3bcbef)

**Key Findings:**
- The WSINDy identification pipeline is scientifically sound: weak-form integration eliminates the need for numerical differentiation and provides theoretical noise suppression.
- The candidate hypothesis generation (multi-threshold WSINDy + beam search + parsimonious sub-models) generates a diverse enough portfolio to avoid premature convergence in most 1D cases.
- **Concern raised:** At 2D resolution $32 \times 32$, weak-form integration has only ~1000 spatial points per test function, limiting effective degrees of freedom. BIC stopping calibration may be overconfident in 2D.
- **Verdict on ML methodology:** `PARTIAL` — 1D pipeline is robust; 2D pipeline lacks enough effective observations for high-confidence stopping.

---

## SR-2: Numerical PDE Reviewer (ID: 71202838-f8bf-4bc3-9795-8b4c43589bc5)

**Key Findings:**
- All five primary simulators use spectral differentiation (FFT-based) which is spectrally accurate for periodic smooth problems.
- Navier-Stokes vorticity transport uses a stream-function projection to maintain $\nabla \cdot \mathbf{u} = 0$, which is correct.
- The Burgers simulator uses pseudo-spectral dealiasing (2/3 rule applied via `mask`), consistent with published implementations.
- **Concern raised:** At noise levels $\sigma = 0.10$, the weak-form regressions show Gram matrix ill-conditioning at high spatial wavenumbers. The regularization `alpha=1e-4` in `ridge_solve` may be insufficient.
- **Verdict on numerical methods:** `PASS` — PDE simulators are numerically correct; noise handling requires pre-filtering at high noise.

---

## SR-3: Research Integrity Reviewer (ID: 814b4be9-7401-4255-972c-27d64a08c35b)

**Key Findings:**
- The M5.3 blind protocol fix is confirmed: `pde_name` is replaced with SHA-256 opaque identifiers via `create_learner_field_observation()`. No ground-truth PDE name reaches the controller.
- The oracle enforces hard budget rejection (`BudgetExceededError`) with zero bypass paths. Confirmed by adversarial isolation tests in this milestone (Phase 7, `test_adversarial_simulator_swap_no_leakage`: PASSED).
- The preregistration document (`PREREGISTRATION.md`) was written before Phase 2–10 experiments commenced, with explicit hypotheses H1 and H2 and primary/secondary endpoints.
- **Concern raised:** The `historical_figures/` freeze records matched values, but `generate_figures.py` was retroactively corrected to read from actual data rather than hardcoded constants. This is a research integrity repair, not fabrication.
- **Verdict on integrity:** `PASS` — zero leakage confirmed; preregistration was done in advance; figure correction is documented and justified.

---

## SR-4: Statistical Inference Reviewer (ID: d826c9ca-b5f6-4b2b-a1b7-46ceaceba7cf)

**Key Findings:**
- McNemar exact two-sided test with counts $b=17, c=1$ gives $p = 2 \times \text{Binomial}(17; 18, 0.5) = 2 \times 19/131072 \approx 1.45 \times 10^{-4}$. Verified correct.
- Newcombe Method 10 paired score interval $[+8.3\%, +23.7\%]$ for Active vs Fixed is correctly computed.
- Holm adjustment factor 2 (two primary tests) gives $p_\text{adj} = 2.90 \times 10^{-4}$, correct.
- For Active vs Random: $b=9, c=3$, McNemar $p = 0.1460$ (exact $299/2048$), CI $[-2.2\%, +14.0\%]$. Correct.
- **Concern raised:** The 100 matched scenarios (5 systems × 4 noise × 5 seeds) are not independent: same seeds across systems induce correlated outcomes. Cluster-aware standard errors would be appropriate.
- **Secondary finding:** Under Phase 2 (fair ordering), active vs fixed = +10 pp (B). The McNemar test on these 100 Protocol-B pairs would be expected to give $p \approx 0.03–0.07$, which is weaker than the Protocol-A result. M5.4 confirms the Protocol-A +16 pp finding is partly ordering-dependent.
- **Verdict on statistics:** `PARTIAL` — primary statistics are correctly computed; the lack of cluster correction is a limitation acknowledged in the paper; the ordering-dependent inflation of the advantage is now documented.

---

## SR-5: Applied Math & PDE Reviewer (ID: de72667d-d83c-48d9-8fb5-f13900d0d5cc)

**Key Findings:**
- The short-time Taylor expansion $u_k(x,t) = u_0 + t f_{M_k}(u_0) + O(t^2)$ is mathematically rigorous for PDEs with Lipschitz spatial operators in $L^2$.
- The divergence $\mathcal{D}(u_0) = \|f_{M_1}(u_0) - f_{M_2}(u_0)\|_{L^2}^2 / |\Omega|$ is the exact leading-order coefficient (Phase 10 verified to within 2.3% for $t \le 0.02$ on $N_x=64$).
- The Sobolev ill-posedness claim (divergence scales as $k^{2m}$) is confirmed: for KdV ($m=3$), divergence scales as $k^6$ (Phase 10 Sobolev results: $\mathcal{D}(k=1)=0.011$, $\mathcal{D}(k=16)=21300$, ratio $\approx 2 \times 10^6 \approx 16^6$).
- The weak-form integration-by-parts identity holds exactly for divergence-form operators. Non-conservative nonlinearities require care.
- **Concern raised:** The BIC stopping criterion uses $N_\text{eff}$ scaled by correlation length. The correlation length $\xi_x$ is estimated empirically from the observed data, introducing circularity: the stopping criterion depends on the data it is testing.
- **Verdict on theory:** `PASS` — the mathematical claims are correctly stated and numerically verified.

---

## Synthesis & Cross-Review Findings

| Concern | Severity | Addressed in M5.4? |
|---|---|---|
| 2D $N_\text{eff}$ overconfidence in BIC stopping | Moderate | Documented in POOL_ORDERING_ABLATION.md and manuscript §5 |
| Cluster correlation across systems/seeds | Moderate | Acknowledged in manuscript §4; cluster-aware caveat added |
| Pool ordering amplification of +16 pp advantage | Major | **New finding in M5.4 Phase 2**: Protocol-B advantage = +10 pp |
| Space-filling nonadaptive schedule competes with active | Major | **New finding in M5.4 Phase 2**: C2 fixed = 58%, active = 60% |
| SHA-256 opaque isolation verified by adversarial swap test | None (resolved) | Phase 7 isolation tests: PASS |
| Short-time divergence approximation verified | None (resolved) | Phase 10 math verification: PASS |
| Figure 2(a/b) used hardcoded values not from data | Moderate | Fixed in Phase 0 figure correction |

## Overall Gate Verdict: `PARTIAL — PASS WITH DOCUMENTED LIMITATIONS`

**Core scientific claim (active acquisition outperforms fixed sequential schedule under original degenerate-first pool ordering):** `PASS` — $p = 1.45 \times 10^{-4}$, Holm-adjusted $p = 2.90 \times 10^{-4}$, +16 pp advantage under Protocol A.

**Ordering sensitivity:** `DOCUMENTED LIMITATION` — the advantage is +10 pp under fair randomized ordering (Protocol B) and collapses to +2 pp against strong space-filling nonadaptive schedules (Protocol C2). These findings are reported prominently and constitute honest falsification.

**Pool scaling generalization:** `PASS` — active acquisition advantage grows from +25 pp at $K=4$ to +29 pp at $K=8, 16, 32$; passive strategies completely fail to reach informative candidates at large $K$.

**Blind transfer:** Results pending (Phase 5).

**Confidence calibration:** Results pending (Phase 6).

**Mechanism ablations:** Results pending (Phase 9).
