# NOMOS Milestone M5.5 — Benchmark Protocol & Evaluation Standards
**Chief Scientific Research Orchestrator & Statistical Methodologist**: Project NOMOS  
**Date**: November 2026  
**Artifact**: `audit/m5_5/BENCHMARK_PROTOCOL.md`

---

## 1. Experimental Integrity & Protocol Architecture

Project NOMOS Milestone M5.5 investigates whether autonomous scientific discovery systems can decouple relative hypothesis selection ($\Delta\text{BIC}$ ranking) from absolute epistemic criticism (model inadequacy detection), thereby eliminating False Confident Identification (FCI) on out-of-grammar, under-excited, and partially observed dynamical systems.

### Protocol Boundaries & Isolation Safeguards
1. **Zero-Leakage Simulator Boundary**:
   Under no circumstances may the learner inspect simulator identities, analytical solution functions, ground-truth differential operator strings, or true parameters. All candidate equations must be generated autonomously from spatiotemporal observation arrays via weak-form projection or differential symbolic search.
2. **Oracle Budget Enforcement**:
   Every call to `oracle.execute_experiment()` increments `query_count`. When `query_count >= max_budget`, the oracle enforces a hard rejection exception. Budgets are matched strictly between baseline and experimental conditions.
3. **Identical Experimental Seeds**:
   All comparative benchmarks are executed across strictly paired random seeds ($\{42, 101, 202, 303, 404, 505, 606, 707, 808, 909\}$) and identical initial candidate pools to guarantee paired statistical validity.

---

## 2. Experimental Conditions

The benchmark contrasts two distinct scientific decision paradigms:

### Condition A: M5.4 Baseline (Relative-Ranking Only)
- **Stopping Rule**: Stops whenever $\Delta\text{BIC} = \text{BIC}_{\text{runner-up}} - \text{BIC}_{\text{top}} \ge 10.0$ and $\text{MSE}_{\text{val}} \le 0.20$.
- **Criticism**: None. It assumes that if a model is substantially better than its competitors within the candidate pool, it must be true.
- **Acquisition Strategy**: `GREEDY_DISAGREEMENT` (maximizes divergence between top two models).

### Condition B: M5.5 Self-Doubt (Absolute Epistemic Adequacy)
- **Stopping Rule**: Requires conjunctive passage of the 5-fold Epistemic Gate:
  1. **Excitation & Numerical Stability**: Short-horizon vector field rollout stability and non-zero dynamic variance ($\text{Var}(u) > 10^{-4}$).
  2. **Collinearity / SVD Conditioning**: Condition number of active design submatrix $\kappa(G_{\text{active}}) \le 500.0$.
  3. **Weak-Form Invariance Gate**: Out-of-sample weak-form relative residual $\le 0.035 + 10.0 \times \sigma_{\text{noise}}$.
  4. **Conjunctive Whitening**: Residual spatial autocorrelation $\rho_s \le 0.35$ and temporal autocorrelation $|\rho_t| \le 0.45$.
  5. **Cross-Regime Parameter Stability**: Parameter invariance across independent experimental fields ($\text{dev} \le 0.45$).
- **Acquisition Strategy**: `ACTIVE_MODEL_CRITICISM` (combines pairwise model discrimination with adversarial high-amplitude and high-curvature excitation).

---

## 3. Physical Benchmark Suite

The protocol benchmarks five distinct physical systems spanning representable, grammar-incomplete, and state-incomplete regimes:

```mermaid
flowchart TD
    subgraph Representable_Physics["Representable (Positive Controls)"]
        KdV["Korteweg-de Vries (KdV): u_t = -u*u_x - u_xxx"]
        Burgers["Viscous Burgers: u_t = -u*u_x + 0.1*u_xx"]
    end
    subgraph Misspecified_Physics["Misspecified (Open-World Falsification)"]
        Sine["Sine-Diffusion: u_t = 0.1*u_xx - sin(u)<br/>(Library: polynomials only)"]
        Rat["Rational-Kinetics: u_t = 0.05*u_xx + u/(1+|u|) - 0.5*u<br/>(Library: polynomials only)"]
        FHN["FitzHugh-Nagumo 1D: u_t = 0.1*u_xx + u - u^3 - v<br/>(State v omitted from observation)"]
    end
```

---

## 4. Evaluation Metrics & Success Criteria

1. **False Confident Identification (FCI) Rate**:
   $$\text{FCI} = \frac{\sum \mathbb{I}(\text{Status} == \text{IDENTIFIED} \land \text{System is Misspecified})}{N_{\text{misspecified}}}$$
   - *Target*: $\text{FCI}_{\text{M5.5}} = 0.0\%$ (elimination of M5.4's $100\%$ false discovery rate).
2. **Tier-1 Recovery Rate on Representable Physics**:
   $$\text{Tier-1} = \frac{\sum \mathbb{I}(\text{Recovered True Operators and No Bogus Terms})}{N_{\text{representable}}}$$
   - *Target*: Retention of $\ge 85\%$ of baseline Tier-1 recovery on KdV and Burgers.
3. **Calibrated Abstention Rate**:
   $$\text{Abstention} = \frac{\sum \mathbb{I}(\text{Status} \in \{\text{NONIDENTIFIABLE}, \text{BUDGET\_EXHAUSTED}\})}{N}$$
4. **Statistical Significance Testing**:
   - Exact one-sided and two-sided McNemar paired test on discordant pairs.
   - Non-parametric cluster-bootstrap 95% confidence intervals across random seeds.
   - Holm-Bonferroni multi-hypothesis error control ($\alpha = 0.05$).
