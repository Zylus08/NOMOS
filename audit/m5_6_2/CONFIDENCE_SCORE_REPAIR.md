# Project NOMOS — Milestone M5.6.2 Confidence Score Calibration
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Target Code:** `nomos/closed_loop/model_adequacy.py` (lines 265–320)  

---

## 1. Problem Statement: Constant 0.0 Confidence Scores in M5.6.1
In Milestone M5.6.1, `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv` recorded `confidence_score = 0.0` across all 80 episodes.
This degenerate behavior had two causes:
1. **Extraction Key Mismatch:** `ClosedLoopController` stored the adequacy report in `step.metadata["adequacy_report"]`, but `run_authoritative_benchmark.py` inspected `step.metadata.get("confidence_score")`, which returned `None`, defaulting to `0.0`.
2. **Hardcoded Fallbacks:** Inside `ModelAdequacyDetector`, multiple diagnostic return paths set `confidence_score = 0.0` or `confidence_score = 0.1` rather than computing an evidence-weighted continuous value.

Because confidence scores were universally zero, risk–coverage curves could not be evaluated, and any claim of "calibrated selective risk" was statistically vacuous.

---

## 2. Repaired Monotonic Scoring Formulation
In M5.6.2, confidence scoring was re-engineered as a continuous monotonic composite score in $[0, 1]$ directly coupled to real physical and statistical margins:

### Step 1: Physical Goodness Margins
Each margin measures distance from the failure threshold:
$$\mu_{\text{weak}} = \text{clip}\left(1.0 - \frac{\epsilon_{\text{weak}}}{\text{NRMSE}_{\text{eff}}}, 0.0, 1.0\right)$$
$$\mu_{\text{vf}} = \text{clip}\left(1.0 - \frac{\text{NRMSE}_{\text{vf}}}{\text{NRMSE}_{\text{eff}}}, 0.0, 1.0\right)$$
$$\mu_{\text{cond}} = \text{clip}\left(1.0 - \frac{\kappa}{\kappa_{\max}}, 0.0, 1.0\right)$$

### Step 2: Composite Adequacy Score
$$S_{\text{adequacy}} = 0.50 \mu_{\text{weak}} + 0.35 \mu_{\text{vf}} + 0.15 \mu_{\text{cond}} \in [0, 1]$$

### Step 3: Statistical Separation Modulation
When a runner-up hypothesis exists in the portfolio, the Bayesian Information Criterion difference $\Delta \text{BIC} = \text{BIC}_{\text{runner}} - \text{BIC}_{\text{top}}$ modulates certainty:
$$\text{sep} = \text{clip}\left(\frac{\Delta \text{BIC}}{2.0 \cdot \Delta \text{BIC}_{\text{threshold}}}, 0.0, 1.0\right)$$
$$C_{\text{adequate}} = S_{\text{adequacy}} \cdot (0.50 + 0.50 \cdot \text{sep}) \in [0, 1]$$

When a candidate fails adequacy testing or the system abstains:
$$C_{\text{inadequate}} = \min(0.25, 0.25 \cdot S_{\text{adequacy}}) \in [0, 0.25]$$

---

## 3. Empirical Verification across 80 Episodes
In `audit/m5_6_2/AUTHORITATIVE_DECISIONS.csv`:
- Certified Class A Identifications (KdV, Burgers, NWS):
  - Mean confidence: **0.627** (range: $[0.373, 0.842]$)
  - KdV mean confidence: **0.842**
  - Burgers mean confidence: **0.669**
  - Newell-Whitehead-Segel mean confidence: **0.373**
- Abstained Class B/C Systems (Sine-Gordon, Rational, Porous Medium, FitzHugh-Nagumo):
  - Mean confidence: **0.038** (strictly bounded in $[0.000, 0.084] \le 0.25$)

### Monotonic Risk–Coverage Behavior (`RISK_COVERAGE.csv`)

| Confidence Threshold $\tau$ | Active Coverage (%) | Active Discoveries | Active Errors (FCI) | Selective Risk (%) |
| :---: | :---: | :---: | :---: | :---: |
| **0.00** | 37.50% (30/80) | 30 | 0 | **0.00%** |
| **0.20** | 37.50% (30/80) | 30 | 0 | **0.00%** |
| **0.40** | 36.25% (29/80) | 29 | 0 | **0.00%** |
| **0.60** | 22.50% (18/80) | 18 | 0 | **0.00%** |
| **0.80** | 12.50% (10/80) | 10 | 0 | **0.00%** |

As threshold $\tau$ increases, coverage smoothly contracts from all 30 representable systems down to the highest-certainty KdV soliton systems, while selective risk remains strictly 0.00%.
The confidence scores are non-zero, continuous, monotonic, and reflective of empirical evidence.
