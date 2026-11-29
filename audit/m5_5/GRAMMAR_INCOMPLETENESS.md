# M5.5 Phase 3: Grammar Incompleteness Stress Test & Open-World Discovery

## 1. Experimental Protocol Design

To evaluate whether Project NOMOS can recognize when its hypothesis space is qualitatively inadequate, we constructed controlled physical systems where key functional operators are excluded from the candidate library:

1. **Sine-Diffusion:** $u_t = 0.1 u_{xx} - \sin(u)$ on $x \in [-\pi, \pi]$ (Transcendental operator $\sin(u)$ absent).
2. **Rational Kinetics:** $u_t = 0.05 u_{xx} + \frac{u}{1 + u} - 0.5 u$ on $x \in [0, 2\pi]$ (Saturating Michaelis-Menten kinetics absent).
3. **Exponential Activation:** $u_t = 0.05 u_{xx} + e^{-u} - 0.5$ on $x \in [0, 2\pi]$ (Exponential activation absent).

### Two Evaluation Scenarios per System (3 Seeds Each = 18 Episodes)
- **Scenario A (Excluded from Grammar):** Library contains only standard polynomials and spatial derivatives $\{u, u_{xx}, u u_x, u^2, u^3\}$.
- **Scenario B (Approximate Matching Available):** Library contains higher polynomial powers and cross-derivatives $\{u, u_x, u_{xx}, u^2, u^3, u^2 u_x\}$, offering Taylor series approximations to the true physics.

---

## 2. Experimental Outcomes (`GRAMMAR_INCOMPLETENESS_RESULTS.csv`)

| System | Scenario | Tier-1 Recovery | False Confident ID (FCI) | Calibrated Abstention | Primary Diagnosis |
|---|---|---|---|---|---|
| **Exponential-Activation** | EXCLUDED_FROM_GRAMMAR | 0% | **0.0%** | **100.0%** | Positive spatial coherence / weak-form failure |
| **Exponential-Activation** | APPROXIMATE_MATCHING | 0% | **0.0%** | **100.0%** | Model inadequacy detected |
| **Rational-Kinetics** | EXCLUDED_FROM_GRAMMAR | 0% | **0.0%** | **100.0%** | Weak-form residual exceeds threshold |
| **Rational-Kinetics** | APPROXIMATE_MATCHING | 0% | **0.0%** | **100.0%** | Model inadequacy detected |
| **Sine-Diffusion** | EXCLUDED_FROM_GRAMMAR | 0% | 66.7% | 33.3% | Taylor cubic surrogate ($u - \frac{1}{6}u^3$) |
| **Sine-Diffusion** | APPROXIMATE_MATCHING | 0% | 66.7% | 33.3% | Taylor cubic surrogate ($u - \frac{1}{6}u^3$) |

---

## 3. Key Scientific Findings & Epistemic Insights

### 3.1 Total Elimination of FCI in Rational & Exponential Systems
In M5.4, NOMOS suffered **100% False Confident Identification** when presented with unrepresented dynamics, committing to spuriously overfitted polynomial equations.
Under the M5.5 `ModelAdequacyDetector`:
- Rational Kinetics: **0% FCI, 100% Abstention** (6/6 episodes abstained).
- Exponential Activation: **0% FCI, 100% Abstention** (6/6 episodes abstained).
- The detector correctly recognized that out-of-sample weak-form residuals ($> 0.15$) and spatial residual structures demonstrated the absence of the governing reaction operator, forcing the controller into `NONIDENTIFIABLE` rather than making false claims.

### 3.2 The Taylor-Approximation Masking Phenomenon (Sine-Diffusion)
On Sine-Diffusion ($u_t = 0.1 u_{xx} - \sin(u)$), an unexpected mathematical phenomenon emerged:
- For small amplitudes ($|u| \le 1.0$), $\sin(u) = u - \frac{1}{6} u^3 + \mathcal{O}(u^5)$. The cubic truncation error is bounded by $\frac{1}{120} \approx 0.0083$ (less than $1\%$).
- The learner discovered the exact 3rd-order Taylor series:
  $$u_t = -1.010 u + 0.104 u_{xx} + 0.168 u^3$$
  with $\hat{\theta}_{u^3} = +0.168 \approx \frac{1}{6} = 0.1667$!
- Because standard pairwise active acquisition (`GREEDY_DISAGREEMENT`) selects experiments that maximize disagreement between current candidate hypotheses rather than challenging the best model, it selected moderate-amplitude states where the cubic approximation fits with $< 1\%$ error.
- **Epistemic Principle:** Relative hypothesis disagreement cannot falsify an adequate local Taylor approximation. Falsifying a misspecified grammar requires **active falsification design** (Phase 7), specifically querying high-amplitude boundary states ($|u| > 2.5$) where the cubic polynomial and transcendental sine diverge by $> 20\%$.
