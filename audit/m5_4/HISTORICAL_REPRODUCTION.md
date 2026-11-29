# PROJECT NOMOS — MILESTONE M5.4 AUDIT REPORT
## Phase 0: Frozen Reproduction & Evidence Integrity

**Date:** 2026-11-28  
**Baseline Commit:** `a0f7ea747520be8be99b7ed492d9a8e5a5071a95`  
**Canonical Dataset:** `audit/m5_3_1/CORRECTED_EPISODES.csv` (480 episodes)  

---

### 1. Canonical 480-Episode Reproduction Summary

All 400 primary benchmark episodes and 80 held-out episodes from M5.3.1 were verified without overwriting raw records.

| Strategy | Primary Tier 1 (N=100) | Held-Out Tier 1 (N=40) | Mean Queries |
|:---|:---:|:---:|:---:|
| `greedy_disagreement` | 45.0% (45/100) | 0.0% (0/40) | 2.49 ± 0.83 |
| `cost_normalized` | 45.0% (45/100) | — | 2.49 ± 0.83 |
| `random` | 39.0% (39/100) | 0.0% (0/40) | 2.55 ± 0.89 |
| `fixed` | 29.0% (29/100) | — | 2.56 ± 0.88 |

#### Paired Contingency Verification ($N=100$ Primary Pairs):
- **Active vs. Fixed:** $n_{11}=28, n_{10}=17, n_{01}=1, n_{00}=54 \implies \Delta = +16.00\%$, exact McNemar $p = 1.45 \times 10^{-4}$, Newcombe 95% CI $[+8.2\%, +23.5\%]$.
- **Active vs. Random:** $n_{11}=36, n_{10}=9, n_{01}=3, n_{00}=52 \implies \Delta = +6.00\%$, exact McNemar $p = 0.1460$, Newcombe 95% CI $[-0.7\%, +12.5\%]$.

---

### 2. Per-System Stratification & Figure 2 Discrepancy

Inspection of `paper/scripts/generate_figures.py` revealed that **Figure 2(a)** (`fig2_recovery_curves.pdf`) and **Figure 2(b)** (`fig3_paired_confidence_intervals.pdf`) contained hardcoded prototype values that directly contradicted the authoritative M5.3.1 records:

1. **Figure 2(a) Discrepancy:**
   - **Hardcoded Plot:** `p_active = [0.35, 0.63, 0.63, 0.63]`, `p_fixed = [0.35, 0.44, 0.51, 0.55]`, `p_random = [0.35, 0.39, 0.42, 0.46]`.
   - **Actual Data:** Because Stage 0 is uninformative for all 5 primary systems, $B=1$ recovery is $0.00$. At $B=2,3,4$:
     - Active: `[0.00, 0.43, 0.45, 0.45]`
     - Fixed: `[0.00, 0.27, 0.29, 0.29]`
     - Random: `[0.00, 0.30, 0.37, 0.39]`
2. **Figure 2(b) Discrepancy (System-Stratified Paired Differences):**

| System | Plotted Active-Fixed | Actual Active-Fixed | Plotted Active-Random | Actual Active-Random |
|:---|:---:|:---:|:---:|:---:|
| **KdV** | +15.0% | **+60.0%** (60% vs 0%) | +25.0% | **+15.0%** (60% vs 45%) |
| **Burgers** | +10.0% | **+5.0%** (35% vs 30%) | +20.0% | **0.0%** (35% vs 35%) |
| **Gray-Scott** | +5.0% | **0.0%** (20% vs 20%) | +15.0% | **0.0%** (20% vs 20%) |
| **FitzHugh-Nagumo** | +10.0% | **0.0%** (35% vs 35%) | +20.0% | **0.0%** (35% vs 35%) |
| **Navier-Stokes** | 0.0% | **+15.0%** (75% vs 60%) | +5.0% | **+15.0%** (75% vs 60%) |
| **Pooled Overall** | +8.0% | **+16.0%** (45% vs 29%) | +17.0% | **+6.0%** (45% vs 39%) |

**Critical Scientific Implication:** The historical Active advantage is NOT uniform across systems; it is concentrated almost entirely in **KdV (+60%)** and **Navier-Stokes (+15%)**, with zero gain in 2D reaction-diffusion systems (Gray-Scott, FitzHugh-Nagumo).

Historical figures were frozen in `audit/m5_4/historical_figures/`, and `paper/scripts/generate_figures.py` was refactored to compute all curves and intervals directly from CSV records.
