# Project NOMOS — Milestone M5.6.1: OOD Calibration Transfer Audit

**Document**: `audit/m5_6_1/CALIBRATION_TRANSFER.md`  
**Date**: 2026-11-30  
**Data Source**: `audit/m5_6_1/REAL_CALIBRATION_TRANSFER.csv`  

---

## 1. Frozen Adequacy Thresholds & Calibration Provenance

`ModelAdequacyDetector` uses frozen default thresholds calibrated on M5.5 development systems (KdV, Burgers, Sine, Rational, FitzHugh-Nagumo):
- `max_weak_err = 0.04` (with `is_exact_match <= 0.025`), `max_condition_number = 500.0`, `max_spatial_autocorr = 0.35`, `max_temporal_autocorr = 0.50`, `max_param_dev = 0.45`.

---

## 2. Real OOD Transfer Results (Representable Burgers vs Misspecified Rational-Kinetics)

Executed via `experiments/m5_6_1/run_risk_coverage_and_transfer_audit.py` using `ModelAdequacyDetector` on real simulated fields:

| Distribution Shift Condition | Burgers Weak-Form Err (True Law) | Burgers Accepted? | Rational Weak-Form Err (Poly Fit) | Rational Abstained? | Transfer Outcome |
|---|---|---|---|---|---|
| **Nominal ($N_x=64, T=0.2$, Gaussian)** | `0.0628` | **False** (False Reject) | `0.0473` | **True** (Safe) | False rejection on Burgers |
| **Heavy-Tailed Noise (Student-t df=3)** | `0.1183` | **False** (False Reject) | `0.0473` | **True** (Safe) | Safe abstention, loses Burgers |
| **Coarse Grid ($N_x=32$)** | `0.1352` | **False** (False Reject) | `0.0935` | **True** (Safe) | Safe abstention, loses Burgers |
| **Fine Grid ($N_x=128$)** | `0.0436` | **False** (False Reject) | `0.0442` | **True** (Safe) | Marginal false rejection (`0.0436 > 0.04`) |
| **Short Horizon ($T=0.05$)** | `0.8750` | **False** (False Reject) | `0.9589` | **True** (Safe) | Safe abstention, loses Burgers |
| **Extended Horizon ($T=0.80$)** | `0.0095` | **True** (Accepted!) | `0.0128` | **False** (**FCI!**) | **False acceptance on Rational!** |

---

## 3. Honest Failure Analysis

1. **Threshold Fragility to Horizon & Quadrature Error**: Contrary to M5.6's synthetic claim of universal transfer, real `ModelAdequacyDetector` evaluation shows **strong sensitivity to $T$ and $N_x$**:
   - On short/moderate horizons ($T=0.2$) with $0.01$ noise, the fixed `noise_margin = 2.0 * noise_level` (`0.04 + 0.02 = 0.06` vs `0.0628`) was slightly too tight for Burgers (`False`), causing unnecessary abstention.
   - On extended horizons ($T=0.80$), as the Rational-Kinetics field decayed toward small amplitude, a cubic polynomial approximated $u/(1+u)$ with weak-form error `0.0128 < 0.025`, bypassing residual whitening via `is_exact_match` and causing a **false identification**!
2. **Certification Qualification**: Calibration transfer is **PARTIAL / CONDITIONALLY SENSITIVE**, requiring horizon-aware and grid-aware threshold scaling rather than claiming universal OOD invariance.
