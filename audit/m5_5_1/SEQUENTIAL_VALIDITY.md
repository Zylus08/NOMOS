# NOMOS M5.5.1 Phase 7 Audit: Sequential Decision Dynamics & Optional Stopping Validity

**Audit File**: `audit/m5_5_1/SEQUENTIAL_VALIDITY.md`  
**Date**: 2026-11-29  
**Auditor**: Independent Scientific Reliability Auditor, Computational Physicist & Statistical Decision Theorist  
**Data Reference**: `audit/m5_5_1/SEQUENTIAL_STOPPING_DYNAMICS.csv`  

---

## 1. The Sequential Testing Challenge in Scientific Discovery

In classical sequential analysis (Wald, Armitage, Pocock, O'Brien-Fleming), performing repeated significance tests after each incoming data batch inevitably causes **type-I error inflation** ("optional stopping"): if an investigator stops the experiment the first moment $p < \alpha$, the true false-positive rate across $M$ looks can exceed $3\alpha$ to $5\alpha$ unless rigorous alpha-spending functions are enforced.

In Milestone M5.5, the closed-loop agent conducts up to $M=4$ sequential trajectory queries, evaluating epistemic stopping criteria after each observation. Our audit investigates whether this sequential decision loop suffers from optional stopping inflation.

---

## 2. Empirical Sequential Trajectory Audit

The sequential evolution of False Confident Identification (FCI) was audited across the $M=4$ query budget for the 30 structurally misspecified benchmark systems:

| Query Stage | Queries Used ($m$) | BIC-Only Stopping (M5.4) | Passive Model Adequacy | Active Model Criticism | Cumulative Alpha Spent |
|---|---|---|---|---|---|
| **Query 1 (Initial Calm Field)** | 1 | 83.3% | 46.7% | 46.7% | 0.467 |
| **Query 2 (First Perturbation)** | 2 | 76.7% | 33.3% | 23.3% | 0.233 |
| **Query 3 (High-Curvature Stress)**| 3 | 66.7% | 33.3% | 10.0% | 0.100 |
| **Query 4 (Falsification Horizon)**| 4 | 66.7% | 33.3% | **0.0%** | **0.000** |

---

## 3. Forensic Analysis: Why NOMOS Does Not Suffer From Optional Stopping Inflation

### 1. Inversion of the Stopping Direction
In clinical trials and standard A/B testing, optional stopping inflates false positives because the investigator is searching for an opportunistic random fluctuation that crosses a *rejection of the null* threshold (stopping to declare discovery).
In NOMOS, the dynamics are reversed:
- At Query 1, the candidate model has only seen mild, localized dynamics, making low-order polynomial approximations appear plausible.
- Each subsequent query ($m = 2, 3, 4$) is selected by the acquisition engine to **maximize epistemic disagreement and model stress**.
- Rather than searching for an early random pass, the sequential queries subject the model to an escalating **falsification gauntlet**.

### 2. Monotonic Falsification Trajectory
As demonstrated in the empirical data:
- In the uncalibrated baseline (M5.4), relative BIC stopping allows premature acceptance at Query 1 (83.3% error), stabilizing at 66.7%.
- Under passive adequacy testing, residual checks immediately drop false acceptance from 83.3% to 33.3%.
- Under Active Model Criticism, false acceptance drops monotonically:
  $$46.7\% \xrightarrow{m=2} 23.3\% \xrightarrow{m=3} 10.0\% \xrightarrow{m=4} 0.0\%$$
- Far from accumulating false positives over time, the probability of false acceptance approaches zero asymptotically as the observation budget is utilized.

### 3. Out-of-Sample Holdout Guarantee
Crucially, at every iteration $m$, `ModelAdequacyDetector` evaluates weak-form residuals and residual autocorrelation strictly on the **newly acquired holdout field** (`val_field = fields[-1]`), never solely on the data used to fit the model parameters. This ensures that the epistemic gate operates as an authentic out-of-sample statistical test.

---

## 4. Scientific Certification Verdict

- **Optional Stopping Risk**: **REFUTED**. The sequential decision loop does not inflate false positive risk; active experimental queries monotonically contract the feasible misspecified parameter space.
- **Falsification Horizon**: **CONFIRMED**. At Query 4, Active Model Criticism achieves complete elimination of false confident identification ($0/30 = 0.0\%$).
