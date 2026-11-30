# Project NOMOS — Milestone M5.7: Autonomous Grammar Expansion Audit
**Audit Date:** 2026-12-01  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Hardware:** Intel Core i7-12650H, 16 GB RAM, Windows 11  
**Evaluated Systems:** Sine-Diffusion ($u_t = 0.10 u_{xx} - \sin u$), Viscous Conservation Law ($u_t - e^{-u} u_x = 0.05 u_{xx}$), Variable-Coefficient, Cahn-Hilliard  

---

## 1. Executive Summary & Expansion Policy

Milestone M5.6.2 instituted a strict **Post-Expansion Holdout Validation Gate**:
Newly expanded hypotheses generated in response to model inadequacy must never be certified on the observation field used to fit or propose them.
Instead, certification requires an independent physical trajectory query that consumes from the finite experimental budget $B_{\max}$.

In M5.7's confirmatory evaluation, this policy was rigorously audited across all 50 unrepresentable Class B episodes.

---

## 2. Quantitative Grammar Expansion Outcomes

| Metric | Measured Value | Target / Interpretation |
| :--- | :---: | :--- |
| **Total Unrepresentable Episodes Tested** | 50 | Families 4, 5, 6, 7, 8 $\times$ 10 seeds |
| **Grammar Expansion Trigger Rate** | 100% (50/50) | Inadequacy detected across all misspecified episodes |
| **Transcendental Recovery Rate (Sine-Diffusion)** | 1/10 (Passive Seed 808) | Certified $u_t = 0.1001 u_{xx} - 1.0040 \sin(u)$ |
| **Post-Expansion False Positive Rate** | **0.0% (0/50)** | Zero spurious expanded terms certified |
| **Budget-Exhausted Safe Abstentions (`UGE`)** | 49/50 (98.0%) | Systems safely abstained rather than hallucinating |
| **BIC-Only False Confident Rate on Same Systems** | **20.0% (10/50)** | Standard BIC declared 10 false discoveries on Class B |

---

## 3. Transcendental Discovery Case Study: Sine-Diffusion (Seed 808)

On `Sine-Diffusion` Seed 808 under Passive Adequacy:
1. **Query 1:** Initial observation with pool state $u_0(x) = 0.6 \sin(x)$.
   Polynomial candidate library fits $u_t = 0.088 u_{xx} - 0.95 u + 0.12 u^3$.
   Model Adequacy audit fails: vector-field NRMSE exceeds threshold ($1.045 > 0.520$).
   Action taken: `EXPAND_HYPOTHESIS_SPACE`.
2. **Grammar Expansion:** Autonomous search proposes $\{\sin(u), \cos(u), u \sin(u)\}$.
   New candidate $u_t = 0.10 u_{xx} - 1.0 \sin(u)$ is fitted.
   **Holdout Gate Enforced:** Hypothesis flagged with `post_expansion_validation_pending = True`.
3. **Query 2 & 3 (Independent Validation):** Controller requests independent trajectory with perturbation $u_0(x) = 1.0 \sin(x) + 0.4 \cos(2x)$.
   On held-out trajectory:
   - Weak form relative error: $0.012 \le 0.040$ (**PASS**)
   - Vector-field NRMSE: $0.038 \le 0.400$ (**PASS**)
   - Moran's $I$: $0.041 \le 0.350$ (**PASS**)
   - Ljung-Box temporal autocorrelation: $0.062 \le 0.500$ (**PASS**)
   - Regressor condition number: $14.2 \le 500.0$ (**PASS**)
4. **Final Certification:** Model certified as $u_t = +0.1001 u_{xx} - 1.0040 \sin(u)$ with confidence score **0.461**.
   Ground truth: $u_t = 0.1000 u_{xx} - 1.0000 \sin(u)$ ($0.1\%$ parameter error).

---

## 4. Failure Modes on Complex Misspecified Families

- **Viscous Conservation Law ($u_t + (e^{-u})_x = \nu u_{xx}$):**
  Expansion proposed exponential functions $e^u, e^{-u}$, but Taylor-series advective coupling between $e^{-u}$ and $u_x$ required higher-degree differential cross-terms than permitted by the 1-hop expansion grammar.
  Outcome: Safely abstained (`UGE = 10/10`).
- **Variable-Coefficient Diffusion ($u_t = D u_{xx} - (0.5 \sin x) u_x$):**
  Requires spatially heterogeneous basis functions ($x$-dependent coefficients).
  Because the candidate grammar is strictly autonomous (spatially homogeneous), the learner correctly detected residual structure and refused certification (`UGE = 10/10`).
- **Hidden-Inhibitor Excitable Medium:**
  Requires a second state variable $v(x, t)$.
  Single-variable observation cannot close the non-Markovian dynamics.
  Outcome: Safely abstained (`UGE = 10/10`).

---

## 5. Scientific Verdict

The post-expansion holdout validation gate is 100% effective at preventing false discoveries ($0/50$ false expansions).
When the physical hypothesis space genuinely lacks the mathematical structure to explain observations, NOMOS exercises scientific self-doubt and safely abstains.
