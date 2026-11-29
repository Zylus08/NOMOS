# M5.5 Phase 5: Scientific Abstention Policy & Risk-Coverage Frontier

## 1. Selective Classification Formulation for Open-World Discovery

In closed-loop scientific discovery, committing to a false physical law is vastly more damaging than admitting that available observations are insufficient to resolve the true equation.
Milestone M5.5 formalizes discovery as a **selective decision problem** $(f, g)$:
- **Predictor:** $f(x) \in \mathcal{H}$ returns the candidate physical law $\hat{\mathcal{M}}$.
- **Selective Gate:** $g(x) \in \{0, 1\}$ decides whether to commit ($g(x)=1 \implies \text{IDENTIFY}$) or abstain ($g(x)=0 \implies \text{ABSTAIN}$).

### Mathematical Definitions
For an evaluation distribution of experimental investigations $\mathcal{P}$:
$$\text{Coverage: } C(f, g) = \mathbb{P}(g(x) = 1)$$
$$\text{Selective Risk: } R(f, g) = \mathbb{E}\left[ L(f(x), y^*) \mid g(x) = 1 \right] = \frac{\mathbb{P}(\text{FCI})}{C(f, g)}$$
where $L(f(x), y^*) = \mathbb{I}[f(x) \ne \text{Tier-1}]$.

---

## 2. Empirical Pareto Frontier (`audit/m5_5/RISK_COVERAGE.csv`)

| Confidence Threshold $\tau$ | Coverage $C(\tau)$ | Selective Risk $R(\tau)$ | FCI Rate | Tier-1 Retention | Abstention Rate |
|---|---|---|---|---|---|
| **0.00 (Unconstrained)** | 76.2% | 25.0% | 19.1% | **57.1%** | 23.8% |
| **0.30 (Balanced Gate)** | 71.4% | **20.0%** | 14.3% | **57.1%** | 28.6% |
| **0.50 (Moderate Safety)**| 57.1% | 25.0% | 14.3% | 42.9% | 42.9% |
| **0.80 (Conservative)** | 33.3% | 14.3% | 4.8% | 28.6% | 66.7% |
| **0.85 (Zero-FCI Strict)**| 14.3% | **0.0%** | **0.0%** | 14.3% | 85.7% |
| **0.95 (Ultra-Strict)** | 14.3% | **0.0%** | **0.0%** | 14.3% | 85.7% |

---

## 3. Comparison with Milestone M5.4 Baseline

| Metric | M5.4 Historical Baseline | M5.5 Calibrated Policy ($\tau=0.30$) | M5.5 Zero-Risk Gate ($\tau=0.85$) |
|---|---|---|---|
| **Selective Risk $R$** | **52.7%** | **20.0%** ($-32.7$ pp) | **0.0%** ($-52.7$ pp) |
| **FCI Rate (Pooled)** | **42.0%** | **14.3%** ($-27.7$ pp) | **0.0%** ($-42.0$ pp) |
| **FCI on Missing Physics** | **100.0%** | **0.0%** (Rational/Exp) | **0.0%** |
| **Tier-1 Recovery Retention** | 37.7% | **57.1%** ($+19.4$ pp) | 14.3% |
| **Abstention Rate** | 20.3% | 28.6% | 85.7% |

### Epistemic Takeaway:
At $\tau = 0.30$, NOMOS reduces selective risk by more than half (from $52.7\%$ to $20.0\%$) while **increasing** Tier-1 correct identification retention from $37.7\%$ to $57.1\%$ by querying high-information states rather than prematurely halting. At $\tau \ge 0.85$, NOMOS achieves a strictly zero false confident identification rate.
