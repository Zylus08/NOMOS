# Project NOMOS — Milestone M5.7: Frozen System Manifest
**Date of Freezing:** 2026-12-01  
**Investigator / Git Identity:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Hardware Baseline:** Intel Core i7-12650H, 16 GB RAM, Windows 11  
**Reference Commit SHA:** `604bdb57b8697e57261dfa46bd2e7e154391f523`  
**Working Tree Status:** Clean, verified passing 134/134 regression tests  

---

## 1. Executive Summary & Freeze Policy

Milestone M5.7 conducts a strictly independent, preregistered confirmatory benchmark to evaluate the scientific generalization of Project NOMOS.
To prevent post-hoc tuning, p-hacking, and retrospective parameter adjustment, the scientific discovery system is frozen at reference commit `604bdb57b8697e57261dfa46bd2e7e154391f523`.
Under no circumstances will candidate grammars, adequacy thresholds, confidence metrics, acquisition policies, or numerical solvers in the core NOMOS engine be modified to accommodate or improve benchmark results on the test families.

---

## 2. Cryptographic Codebase Manifest (SHA-256 Hashes)

### Core Closed-Loop Engine (`nomos/closed_loop/`)
| Module File | SHA-256 Digest |
| :--- | :--- |
| `nomos/closed_loop/__init__.py` | `4337ce90581d0d09886da4814cc43a871e8cc9d2302a145d458d7fa9cf22b72c` |
| `nomos/closed_loop/acquisition.py` | `92632bdd26c85e633aa2a4dc2966c9e8665495b982662138b62fb2d1de61e05d` |
| `nomos/closed_loop/controller.py` | `e64472124c2f3af096f3723085f4d8a794c9e8e165a0bc690212da5928b960e0` |
| `nomos/closed_loop/diagnostics.py` | `1e3f0d247393d7ee3044d2bf2864a431c7f1d231e936b8536b2fbd6aabda120d` |
| `nomos/closed_loop/model_adequacy.py` | `27ea113c46d6ba9f453fb87bd918f9351bc1e531652391c28fae5a2276ab4ab0` |
| `nomos/closed_loop/oracle.py` | `ee96b1b926d826507d88c18a40f3493732fe637f713fcddd6e84a9eb777fce31` |
| `nomos/closed_loop/portfolio.py` | `dbe5f21bc819dd040df058842d773428b11c1e4cc937d312b1522711355d6bb9` |

### Core PDE Operators & Discovery (`nomos/pde/`)
| Module File | SHA-256 Digest |
| :--- | :--- |
| `nomos/pde/__init__.py` | `bbb1d07bf5d366a72d615f1ed9a1691a8ec820c6549aeddc45b40f7f2ae8b3b1` |
| `nomos/pde/active_identifiability.py` | `3120bce85c149ba8458cd75ce11191eafa4f0521d08683b30130f4196f6cc38a` |
| `nomos/pde/grammar.py` | `919f7dd17d7c5e9aadfcbaa38cec141d7a2956a66535bd705a953ca1291a1942` |
| `nomos/pde/isolation.py` | `5f4c8dc5b8bd2c409eeeede03c7cde8d6d35bf5b89487b4185a47b89eb75be60` |
| `nomos/pde/neural_surrogate.py` | `e528f839863743b98590e8d12ba3038f82fb2a896a3fae1d65d9fdf2db3ae6a5` |
| `nomos/pde/operators.py` | `1e504625addb90655f4865805dec5581a4b02838544b48a78465676eb16632f6` |
| `nomos/pde/schema.py` | `3b8915f38b2c74eed17e7113675da75b6576abd5d72be1ed05f0a6f81b27cb43` |
| `nomos/pde/strong_form.py` | `2ba6a35231618501f18021845efe9ba5d9336df7bdf126c8a70d523e244b5502` |
| `nomos/pde/symbolic_search.py` | `a033f854719438541476fcf92ba997172c89a463de4f70720369563e2c368f22` |
| `nomos/pde/weak_form.py` | `2bbc65f5dabfe15b3429aeed939204ea2fc31ec591c512227c236e5e00622120` |
| `nomos/pde/weak_form_2d.py` | `e020607f6d1afd2cf9c65faf241f0948ffeef54f3d868e6ced0cdf55b9acdb02` |

### Core Simulators & Physics (`nomos/pde/simulators/`, `nomos/physics/`)
| Module File | SHA-256 Digest |
| :--- | :--- |
| `nomos/pde/simulators/base.py` | `eb70e33a3fc18c392c0acab489e63034ade9896ae710fe8aeeeaa7d04bf67a86` |
| `nomos/pde/simulators/burgers.py` | `48a676c44aab31c1a576b490075b22c7bb6ed6e30d280ed26c66ac7878b42684` |
| `nomos/pde/simulators/cahn_hilliard.py` | `91d1a4183b26d4d225e9233f21b006e4fe761bdca0d9459c73bfc28f07089502` |
| `nomos/pde/simulators/fitzhugh_nagumo.py` | `578173e44ef678abb9dee82120a7ec25f1749e09332dc6cf9249b54cf4a30782` |
| `nomos/pde/simulators/heat.py` | `85252007a0b35cf6cad22c0e352f9b313adfe80c7ec31069352d9fb8354b93be` |
| `nomos/pde/simulators/kdv.py` | `7a5bf2709d8d19bc290f4798b70cec1ffc2d7190c93e8152e7115edb4dba2658` |
| `nomos/pde/simulators/kuramoto_sivashinsky.py` | `4b0d8ef8fd7211974bac8ddc8518ac947972d883d0b7eae7dea7fc26745bf224` |
| `nomos/simulators/porous_medium.py` | `c83a54b424eafe59a6886e92cb1f237ef3945ca69539fb04bb5ec44342a8b98b` |

---

## 3. Candidate Grammar Specifications

### Standard 1D Differential Operator Grammar $\mathcal{G}_{\text{std}}$
- **State variables:** $u(x, t)$
- **Spatial derivatives:** $\partial_x^k u$ for $k \in \{1, 2, 3, 4\}$
- **Polynomial powers:** $u^p$ for $p \in \{1, 2, 3\}$
- **Cross-advective nonlinear terms:** $u^p \partial_x u$ for $p \in \{1, 2\}$
- **Total primitive basis size:** 14 terms:
  $\{u, u^2, u^3, u_x, u u_x, u^2 u_x, u_{xx}, u u_{xx}, u^2 u_{xx}, u_{xxx}, u u_{xxx}, u_{xxxx}, u^2, 1\}$
- **Sparsity Regularizer:** STLSQ with threshold $\lambda_{\text{threshold}} = 0.05$, ridge $\alpha = 10^{-4}$.

### Extended Grammar Library (Triggered via Autonomous Expansion)
- **Transcendental Grammar $\mathcal{G}_{\sin}$:** Adds $\{\sin(u), \cos(u), u \sin(u)\}$.
- **Rational Grammar $\mathcal{G}_{\text{rat}}$:** Adds rational denominators $\frac{1}{1 + \beta u}$.
- **Coupled Multichannel Grammar $\mathcal{G}_{\text{2var}}$:** Adds state $v(x, t)$ and cross-coupling terms.

---

## 4. Model Adequacy Diagnostic Suite & Thresholds

Every candidate hypothesis $\hat{\mathcal{M}}$ must satisfy the strict logical conjunction:
$$\text{Adequate}(\hat{\mathcal{M}}) \iff \bigwedge_{j=1}^5 \mathcal{D}_j(\hat{\mathcal{M}}) = \text{PASS}$$

| Diagnostic $\mathcal{D}_j$ | Implementation Function | Acceptance Threshold | Failure Action |
| :--- | :--- | :--- | :--- |
| **$\mathcal{D}_1$: Weak Form Integral Error** | `WeakFormPDEDiscovery.evaluate_residual` | $\epsilon_{\text{weak}} \le 0.04$ | Abstain (`UGE`) |
| **$\mathcal{D}_2$: Vector-Field Rollout NRMSE** | `ModelAdequacyDetector._evaluate_nrmse` | $\text{NRMSE} \le 0.40$ (for $d \le 2$);<br>$\text{NRMSE} \le 35.0 + 5.0 d$ (for $d \ge 3$) | Abstain (`UGE`) |
| **$\mathcal{D}_3$: Spatial Residual Whitening** | `compute_morans_i` | Moran's $\|I\| \le 0.35$ (or $\sigma_{\text{res}}^2 < 10^{-6}$) | Abstain (`UGE`) |
| **$\mathcal{D}_4$: Temporal Residual Whitening** | `ljung_box_test(lag=5)` | Ljung-Box $p \ge 0.01$ or autocorr $\le 0.50$ (or $\sigma_{\text{res}}^2 < 10^{-6}$) | Abstain (`UGE`) |
| **$\mathcal{D}_5$: Conditioning & Identifiability** | `compute_regressor_condition_number` | $\kappa(\mathbf{\Theta}) \le 500.0$ | Abstain (`UGE`) |

### Continuous Monotonic Confidence Formulation
The confidence score $C(\hat{\mathcal{M}}) \in [0, 1]$ is computed as the geometric margin:
$$C(\hat{\mathcal{M}}) = \prod_{j=1}^5 \max\left(0, 1 - \frac{M_j}{T_j}\right)^{w_j}$$
where $M_j$ is the measured metric, $T_j$ is the acceptance threshold, and $\sum w_j = 1$.
- Any violated threshold forces $C(\hat{\mathcal{M}}) \le 0.10$.
- Certified discoveries require $C(\hat{\mathcal{M}}) \ge 0.40$.

---

## 5. Acquisition Policies & Budget Controls

1. **Active Disagreement Acquisition (`AcquisitionStrategy.GREEDY_DISAGREEMENT`):**
   Selects next initial condition $u_0^{(k+1)} \in \mathcal{U}_{\text{pool}}$ maximizing trajectory variance among top-ranking BIC models:
   $$u_0^* = \arg\max_{u_0 \in \mathcal{U}_{\text{pool}}} \frac{1}{|\mathcal{H}_{\text{top}}|} \sum_{\mathcal{M} \in \mathcal{H}_{\text{top}}} \|\Phi_{\mathcal{M}}(u_0) - \bar{\Phi}(u_0)\|_2^2$$
2. **Passive Random Acquisition (`AcquisitionStrategy.PASSIVE_RANDOM`):**
   Selects $u_0^{(k+1)}$ uniformly at random without regard to model predictions.
3. **Space-Filling Nonadaptive Baseline (`AcquisitionStrategy.SPACE_FILLING`):**
   Deterministic quasi-Monte Carlo (Sobol sequence) covering parameter / amplitude space prior to observation.
4. **Physical Query Budget Accounting:**
   - Maximum allowed queries per episode: $B_{\max} = 6$.
   - Post-expansion holdout validation queries consume budget from $B_{\max}$.
   - Stopping rule: Early termination if top model passes all adequacy checks with $C \ge 0.85$ and $\Delta\text{BIC} \ge 10.0$.

---

## 6. Verification Status

All 134 regression tests passed on Windows 11 hardware (`618352b8-b140-47f2-80eb-28a708684d6b/task-5908`).
The system is locked for the M5.7 independent confirmatory evaluation.
