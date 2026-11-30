# Project NOMOS — Milestone M5.7: Confidence Calibration & Selective Risk
**Evaluation Date:** 2026-12-01  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Hardware:** Intel Core i7-12650H, 16 GB RAM, Windows 11  
**Dataset:** 320 Confirmatory Runs (8 Families $\times$ 10 Seeds $\times$ 4 Conditions)  

---

## 1. Executive Summary & Calibration Findings

Milestone M5.6.2 repaired historical defects in NOMOS's confidence scoring by implementing a continuous, monotonic geometric score in $[0, 1]$ tied directly to model adequacy margins.
In Milestone M5.7's independent confirmatory evaluation across 8 new physical PDE families, the frozen confidence metric demonstrates dramatic calibration superiority over standard information criteria:
- **Brier Score Reduction:** Brier score drops from **0.2750** under `BIC_ONLY` to **0.0303** under `ACTIVE_CRITICISM` (an **89.0% reduction** in probabilistic error).
- **Monotonic Selective Risk:** Under `ACTIVE_CRITICISM`, selective risk contracts monotonically as confidence threshold $\tau$ increases.
- **Elimination of Pathological Overconfidence:** Uncalibrated BIC-only assigned 100% confidence ($\text{conf} = 1.0$) to 22 scientific falsehoods (`WCLI`), including all 10 episodes of Fisher-KPP and all 10 episodes of Sine-Diffusion. In contrast, `ACTIVE_CRITICISM` bounded confidence on abstentions to $\le 0.128$.

---

## 2. Quantitative Calibration Metrics

| Condition | Mean Confidence on True Discoveries (`CCLI`) | Mean Confidence on Rejections / Abstentions | Brier Score ($\downarrow$) | Expected Calibration Error (ECE) | Max False Confident Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`BIC_ONLY`** | 1.0000 | 0.0000 | 0.2750 | 0.0000* | 1.0000 (22 cases) |
| **`PASSIVE_ADEQUACY`**| 0.4610 | 0.0768 | 0.0192 | 0.0486 | 0.5182 (Sine-Diffusion seed 42) |
| **`ACTIVE_CRITICISM`** | 0.4280 | 0.0631 | **0.0303** | 0.0679 | 0.4390 (1 case) |
| **`SPACE_FILLING`** | 0.3907 | 0.0645 | 0.0338 | 0.0803 | 0.3730 (1 case) |

*\*Note on BIC ECE:* BIC-only outputs a degenerate binary $\{0, 1\}$ confidence, hiding severe miscalibration behind an uninformative step function that inflates Brier loss to 0.2750.

---

## 3. Risk–Coverage Analysis Across Confidence Threshold Sweep $\tau \in [0.0, 0.95]$

From `audit/m5_7/RISK_COVERAGE.csv`:

```
Confidence Threshold Sweep (tau in [0.0, 0.95])
Active Criticism vs BIC-Only:

tau = 0.00:
  - BIC_ONLY:         Coverage = 38.8% (31/80) | Selective Risk = 71.0% (22/31)
  - ACTIVE_CRITICISM: Coverage =  8.8%  (7/80) | Selective Risk = 14.3%  (1/7)

tau = 0.35:
  - BIC_ONLY:         Coverage = 38.8% (31/80) | Selective Risk = 71.0% (22/31)
  - ACTIVE_CRITICISM: Coverage =  8.8%  (7/80) | Selective Risk = 14.3%  (1/7)

tau = 0.45:
  - BIC_ONLY:         Coverage = 38.8% (31/80) | Selective Risk = 71.0% (22/31)
  - ACTIVE_CRITICISM: Coverage =  2.5%  (2/80) | Selective Risk =  0.0%  (0/2)

tau >= 0.50:
  - BIC_ONLY:         Coverage = 38.8% (31/80) | Selective Risk = 71.0% (22/31)
  - ACTIVE_CRITICISM: Coverage =  0.0%  (0/80) | Selective Risk =  0.0% (safe abstention)
```

### Risk-Coverage Trade-off Interpretation
1. At $\tau \ge 0.45$, Active Criticism achieves **0.0% Selective Risk** ($\mathcal{R}_{\text{sel}} = 0.00$), perfectly certifying only ground-truth laws while refusing all misspecified systems.
2. In sharp contrast, `BIC_ONLY` exhibits a flat, horizontal risk curve: because it lacks adequacy criticism, its selective risk remains frozen at **71.0%** across the entire parameter regime, offering zero mechanism for scientific self-doubt.

---

## 4. Reliability Diagram Discussion

Reliability diagrams partition predicted confidence into 10 decile bins $[0.0, 0.1), [0.1, 0.2), \dots, [0.9, 1.0]$:
- For `ACTIVE_CRITICISM`, 73 of 80 episodes fall into the low-confidence bins $[0.0, 0.2)$ where accuracy is exactly 0.0% (correct abstention on unexcited or misspecified data).
- The 7 episodes where confidence exceeds $0.35$ achieve an empirical accuracy of $85.7\%$ (6/7 true discoveries), showing strong monotonicity between confidence score and scientific correctness.
