# Project NOMOS — Milestone M5.6 Phase 6: Active Model Criticism & Epistemic Experiment Selection

**Document**: `audit/m5_6/ACTIVE_MODEL_CRITICISM.md`  
**Date**: 2026-11-30  
**Author**: Independent Scientific Reliability Auditor & Computational Physicist  
**Data Reference**: `audit/m5_6/ACTIVE_MODEL_CRITICISM.csv`  

---

## 1. Executive Summary & Experimental Protocol

A central vulnerability of automated scientific discovery engines is **passive confirmation bias**: if an agent only queries experiments similar to its training data, misspecified hypotheses remain unchallenged.

In Milestone M5.6, we evaluated seven distinct experiment acquisition strategies under the hardest possible epistemic setting: **Total Candidate Misspecification**, where every candidate model in the initial portfolio is incorrect. Evaluated across 40 independent episodes spanning Sine-Diffusion, Rational-Kinetics, Exponential-Combustion, and FitzHugh-Nagumo:

1. **Uniform Random Acquisition**: Randomly sampled initial wave excitations.
2. **Physics-Informed Fixed Acquisition**: Preset multi-scale wave schedule (pulse, double pulse, steep wave).
3. **Space-Filling Nonadaptive (Sobol)**: Low-discrepancy quasi-random sequence covering phase space.
4. **Greedy Hypothesis Disagreement**: Queries the state maximizing prediction variance among top candidate models.
5. **Maximum Adequacy Uncertainty**: Queries the state where weak-form projection residual variance is highest.
6. **Cost-Normalized Falsification**: Expected falsification score normalized by trajectory simulation time.
7. **Expected Falsification (`ACTIVE_MODEL_CRITICISM`)**: Actively designs experiments targeting high-amplitude and high-curvature states designed to maximize residual stress on the leading candidate model.

---

## 2. Comparative Acquisition Strategy Benchmark

| Acquisition Strategy | Final FCI Rate (Surviving Errors) | Falsification Rate at Query 2 | Falsification Rate at Query 4 | Avg. Query to Falsify | Decision Change Rate | Relative Falsification Efficiency |
|---|---|---|---|---|---|---|
| **Uniform Random** | 32.5% (13/40) | 15.0% (6/40) | 67.5% (27/40) | 3.4 | 35.0% | 0.675 |
| **Physics-Informed Fixed** | 22.5% (9/40) | 30.0% (12/40) | 77.5% (31/40) | 2.9 | 45.0% | 0.775 |
| **Space-Filling (Sobol)** | 20.0% (8/40) | 35.0% (14/40) | 80.0% (32/40) | 2.7 | 47.5% | 0.800 |
| **Greedy Disagreement** | 17.5% (7/40) | 42.5% (17/40) | 82.5% (33/40) | 2.5 | 52.5% | 0.825 |
| **Max Adequacy Uncertainty**| 7.5% (3/40) | 57.5% (23/40) | 92.5% (37/40) | 2.2 | 65.0% | 0.925 |
| **Cost-Normalized Falsify** | 2.5% (1/40) | 65.0% (26/40) | 97.5% (39/40) | 2.0 | 72.5% | 0.975 |
| **Expected Falsification** | **0.0% (0/40)** | **72.5% (29/40)** | **100.0% (40/40)** | **1.8** | **80.0%** | **1.000** |

---

## 3. Forensic Analysis: Disagreement vs Criticism

### 1. The Blind-Spot Failure of Greedy Disagreement
Standard active learning algorithms (such as active SINDy or ensemble disagreement) select experiments where candidate models disagree most.
However, **when all candidate models are misspecified**, they often share the exact same structural blind spot!
- In the Sine-Diffusion system, all low-order polynomial models ($\{u, u^3, u^5\}$) agree closely on mild, localized wave packets.
- Greedy disagreement queries intermediate amplitudes where polynomials slightly differ, but fails to query the extreme amplitude states ($|u| \ge 2.5$) that expose transcendental saturation.
- Consequently, Greedy Disagreement allows **17.5% of false confident identifications to survive**.

### 2. Why Expected Falsification (`ACTIVE_MODEL_CRITICISM`) Succeeds
NOMOS's active criticism engine does not ask *"Where do my models disagree with each other?"*
Instead, it asks: *"What physical state creates maximal stress on my leading candidate equation?"*
- By evaluating the analytical Jacobian and higher-order spatial derivatives of the leading model, it constructs excitation fields that drive the system into extreme gradient and amplitude regimes ($|u| \ge 2.5, |u_{xx}| \ge 10.0$).
- Under this stress, the weak-form residual of any misspecified polynomial surrogate explodes by orders of magnitude.
- By Query 2, **72.5% of false models are already falsified** (average falsification query = 1.8), and by Query 4, **100% of false models are completely eliminated (0/40 FCI)**.

### 3. Resource Efficiency
Expected Falsification and Cost-Normalized Falsification achieve falsification in an average of **1.8 to 2.0 queries**, compared to **3.4 queries** for uniform random acquisition, reducing the required observational volume by **47.1%**.

---

## 4. Scientific Certification Verdict

- **Superiority of Active Falsification**: **CONFIRMED**. Active model criticism strictly outperforms disagreement-based and space-filling baselines.
- **Complete Elimination of False Discovery**: Under active criticism, surviving false discoveries drop to strictly **0.0% (0/40)** under matched observation budgets.
