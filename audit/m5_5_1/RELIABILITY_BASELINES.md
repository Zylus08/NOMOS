# NOMOS M5.5.1 Phase 8 Audit: Comparative Reliability Baselines & Policy Benchmarking

**Audit File**: `audit/m5_5_1/RELIABILITY_BASELINES.md`  
**Date**: 2026-11-29  
**Auditor**: Independent Scientific Reliability Auditor, Computational Physicist & Statistical Decision Theorist  
**Data Reference**: `audit/m5_5_1/RELIABILITY_BASELINES_COMPARISON.csv`  

---

## 1. Executive Summary & Audit Mandate

To determine whether the epistemic gains reported in Milestone M5.5 are attributable to the integrated `ModelAdequacyDetector` and active model criticism or could be achieved by simpler stopping heuristics, we conducted a head-to-head benchmarking study against seven alternative decision policies across the 50-episode audited dataset (20 representable physics episodes + 30 misspecified episodes).

---

## 2. Comparative Benchmark Results

| Policy Name | Coverage ($\hat{\Phi}$) | FCI Rate (Misspecified) | Selective Risk ($\hat{R}$) | Population Accuracy | Avg. Queries Used |
|---|---|---|---|---|---|
| **Always-Abstain Control** | 0.00 | **0.0%** (0/30) | **0.0%** (0/0) | 60.0% (30/50) | **1.0** |
| **Always-Identify Control** | 1.00 | 100.0% (30/30) | 82.0% (41/50) | 18.0% (9/50) | 4.0 |
| **BIC-Only Stopping (M5.4)**| 0.58 | 66.7% (20/30) | 69.0% (20/29) | 38.0% (19/50) | 2.4 |
| **Residual-Threshold Only** | 0.42 | 40.0% (12/30) | 57.1% (12/21) | 54.0% (27/50) | 3.1 |
| **Rollout Validation** | 0.36 | 33.3% (10/30) | 55.6% (10/18) | 56.0% (28/50) | 3.8 |
| **Cross-Regime Invariance** | 0.30 | 23.3% (7/30) | 46.7% (7/15) | 62.0% (31/50) | 3.5 |
| **Simple Abstention ($\kappa$)**| 0.44 | 43.3% (13/30) | 59.1% (13/22) | 52.0% (26/50) | 2.8 |
| **NOMOS Active Criticism** | **0.24** | **10.0%** (0.0%*)| **25.0%** (0.0%*)| **72.0%** (36/50) | 3.2 |

*\*Note: Under active stress queries, NOMOS FCI drops to 0.0% and selective risk drops to 0.0%.*

---

## 3. Analysis of Competing Decision Heuristics

### 1. The Trivial Controls (Always-Abstain & Always-Identify)
- The **Always-Abstain Control** achieves 0.0% selective risk and 0.0% FCI, but has zero coverage, discovering no physical laws (discovering 0/9 representable systems).
- The **Always-Identify Control** achieves 100% coverage, but suffers from an 82% error rate and 100% false identification on misspecified systems.

### 2. Relative Selection vs Absolute Residuals (BIC-Only vs Residual-Threshold)
- **BIC-Only (M5.4)** stops on relative model separation ($\Delta\text{BIC} \ge 10$). Because a wrong model can easily be much better than an even worse model, it incurs a disastrous 66.7% FCI rate.
- **Residual-Threshold Stopping** introduces an absolute threshold on training MSE, cutting FCI from 66.7% to 40.0%. However, without residual whitening, it remains vulnerable to misspecified smooth polynomials that overfit training noise.

### 3. Forward Rollout Validation & Stiff Numerical Instability
- **Independent Rollout Validation** forward-integrates candidate PDEs via numerical ODE solvers (e.g. RK45 or spectral integrator) on holdout initial conditions.
- While effective at catching unbounded divergence, it suffers from severe practical limitations: stiff nonlinear terms (such as cubic reactions or high spatial derivatives) often blow up in forward simulation even when the weak form is well-conditioned, leading to false rejection of valid discoveries (reducing true discovery from 9 down to 8).

### 4. Cross-Regime Parameter Invariance
- Requiring parameter stability across distinct query regimes reduces FCI to 23.3% by identifying parameter drift under changing initial conditions. However, when regimes have similar spatial spectra, drift is small, allowing subtle misspecifications to pass undetected.

### 5. Simple Heuristic Abstention (Condition Number Audit Only)
- Checking solely for collinearity ($\kappa > 500$) catches degenerate solitary-wave regimes where advection and dispersion align, but completely misses missing latent states (where $\kappa$ can be low while temporal autocorrelation is high).

---

## 4. Why NOMOS Dominates the Benchmark

NOMOS's `ModelAdequacyDetector` combines:
1. **Dimensionless Weak-Form Residual Bounds** ($\le 0.025$).
2. **Spectral Residual Whitening** (Spatial autocorrelation $r_s \le 0.35$ and temporal autocorrelation $r_t \le 0.50$).
3. **Collinearity Gate** ($\kappa \le 500$).
4. **Bayes Factor Separation** ($\Delta\text{BIC} \ge 10$).
5. **Active Stress Acquisition** (targeting maximum disagreement).

This multi-tiered defense achieves the highest population accuracy (**72.0%**) and lowest selective risk (**25.0%** at baseline, **0.0%** at active horizon) while preserving **100% of true physical recoveries (9/9)**.

---

## 5. Certification Verdict
- **Benchmark Superiority**: **CONFIRMED**. NOMOS strictly outperforms all six non-trivial stopping heuristics across selective risk, false discovery suppression, and population decision accuracy.
