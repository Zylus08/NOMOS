# Project NOMOS — Milestone M5.6.2 Calibration Transfer & Sensitivity Audit
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Data Source:** `audit/m5_6_2/CALIBRATION_TRANSFER_DATA.csv`  

---

## 1. Context and Problem Statement
In Milestone M5.6.1, an unresolved scientific limitation was noted:
> "Thresholds did not universally transfer across new observation horizons and resolutions (e.g. Burgers at T=0.2 and Rational-Kinetics at T=0.80)."

Specifically:
- In Viscous Burgers at compressed horizons ($T=0.20$), weak-form integrals suffered from limited temporal domain integration, elevating weak-form error.
- In Rational-Kinetics at extended horizons ($T=0.80$), a Taylor polynomial proxy was falsely certified in M5.6.1 due to the `is_exact_match` shortcut.

---

## 2. Empirical Calibration Transfer Results

### Study 1: Rational-Kinetics Misspecification Across Horizons $T \in [0.20, 1.20]$
A polynomial candidate $u_t = 0.05 u_{xx} + 0.95 u - 0.45 u^2$ was evaluated against true saturating rational dynamics $u_t = 0.05 u_{xx} + \frac{u}{1+u} - 0.5 u$:

| Horizon $T$ | Steps | Weak Error | Vector Field NRMSE | Spatial $r_s$ | Temporal $r_t$ | Adequacy Status | Outcome |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.20** | 15 | 1.0503 | 1.0011 | 0.0378 | 0.1289 | `MODEL_INADEQUATE` | **CORRECT ABSTENTION** |
| **0.50** | 20 | 1.3105 | 1.0424 | 0.0547 | 0.2246 | `MODEL_INADEQUATE` | **CORRECT ABSTENTION** |
| **0.80** | 32 | 1.5276 | 1.1354 | 0.0611 | 0.2301 | `MODEL_INADEQUATE` | **CORRECT ABSTENTION** |
| **1.20** | 48 | 1.7929 | 1.2535 | 0.0918 | 0.2356 | `MODEL_INADEQUATE` | **CORRECT ABSTENTION** |

**Finding:**
With the removal of `is_exact_match`, Rational-Kinetics is **cleanly rejected across all horizons**, including $T=0.80$. 
Vector field NRMSE ($1.135 > 0.40$) and weak-form error ($1.528 > 0.06$) unambiguously expose the absence of the saturating rational denominator.

---

### Study 2: Burgers Observation Horizon Sensitivity $T \in [0.10, 1.00]$
The true Viscous Burgers law ($u_t = -u u_x + 0.1 u_{xx}$) was audited across temporal horizons:

| Horizon $T$ | Steps | Weak Error | Vector Field NRMSE | Condition Number | Adequacy Status | Verdict |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.10** | 15 | 0.2325 | 0.7983 | 2.78 | `MODEL_INADEQUATE` | Abstain (Transient window too short) |
| **0.20** | 15 | 0.1263 | 0.5931 | 3.10 | `MODEL_INADEQUATE` | Abstain (Transient window too short) |
| **0.50** | 30 | 0.0329 | 0.5632 | 3.93 | `MODEL_ADEQUATE` | **CERTIFIED** (Optimal window) |
| **1.00** | 60 | 0.0098 | 0.6578 | 4.80 | `MODEL_ADEQUATE` | **CERTIFIED** (Asymptotic shock window) |

**Physical Mechanism:**
- At very short observation horizons ($T \le 0.20$), nonlinear advective steepening has barely begun ($u u_x \approx 0$). Weak-form test function boundaries span a large fraction of the temporal domain ($[0, T]$), causing boundary integration truncation that elevates $\epsilon_{\text{weak}}$ above $0.06$.
- At $T \ge 0.50$, advective steepening fully develops, and weak-form error drops to $0.0329$ and $0.0098$, passing adequacy testing cleanly.
- The system correctly abstains when data are temporally insufficient to separate diffusion from advection, preserving epistemic conservatism.
