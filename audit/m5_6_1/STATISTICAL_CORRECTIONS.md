# Project NOMOS — Milestone M5.6.1: Statistical Corrections & Cluster-Aware Uncertainty

**Document**: `audit/m5_6_1/STATISTICAL_CORRECTIONS.md`  
**Date**: 2026-11-30  
**Data Sources**: `audit/m5_6_1/AUTHORITATIVE_PAIRED.csv`, `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv`  

---

## 1. Episode-Level Paired McNemar Test ($N_{\text{valid}} = 70$)

Comparing M5.4 (`GREEDY_DISAGREEMENT`, no adequacy audit) vs M5.6.1 (`ACTIVE_MODEL_CRITICISM`, adequacy audit enabled) on FCI (`ICLI`) across the 70 numerically valid episodes:
- $a = 0$ (both `ICLI`)
- $b = 20$ (M5.4 `ICLI`, M5.6.1 no `ICLI` — 10 Sine-Diffusion + 10 Rational-Kinetics)
- $c = 1$ (M5.4 no `ICLI`, M5.6.1 `ICLI` — `m561_expo_303`)
- $d = 49$ (neither `ICLI`)
- **Exact Two-Sided McNemar $p$-value**: $\text{binomtest}(20, 21, 0.5) = \mathbf{2.098 \times 10^{-5}}$.

---

## 2. Cluster-Level & Effective Sample Size Correction

Because the 70 valid episodes consist of 10 random seeds per PDE family ($m=10$, $k=7$ families):
- **Intra-Class Correlation ($\text{ICC}$)** of paired FCI difference $d_{ij}$: **$\text{ICC} = 0.945455$**
- **Design Effect ($\text{DEFF} = 1 + (m - 1)\rho$)**: **$\text{DEFF} = 9.5091$**
- **Effective Sample Size ($N_{\text{eff}} = 70 / \text{DEFF}$)**: **$N_{\text{eff}} = 7.36$** (essentially the 7 physical families).
- **Cluster-Level Hypothesis Tests ($k = 7$ families)**:
  - Non-zero family FCI differences: Sine-Diffusion (`+1.0`), Rational-Kinetics (`+1.0`), Exponential Combustion (`-0.1`).
  - **Family-Level Exact Sign Test**: **$p = 1.000$** (2 positive vs 1 negative).
  - **Family-Level Wilcoxon Signed-Rank Test**: **$p = 0.276$** (non-significant).

**Scientific Conclusion**: Episode-level significance ($p = 2.10 \times 10^{-5}$) demonstrates consistent improvement *within the 7 tested systems*, but $N_{\text{families}} = 7$ is too small to establish statistically significant family-level generalization across arbitrary PDE families.

---

## 3. Corrected Exact Clopper–Pearson 95% Uncertainty Intervals (Unadjusted for Clustering)

| Metric | Observed | Point Estimate | 95% Clopper–Pearson CI | Caveat |
|---|---|---|---|---|
| **M5.4 Selective Risk** | 20 / 50 | 40.00% | `[26.41%, 54.82%]` | Pooled across 7 valid families |
| **M5.6.1 Selective Risk** | 1 / 38 | **2.63%** | **`[0.067%, 13.81%]`** | Heterogeneous pool (30 Class A + 7 Sine + 1 Expo) |
| **Passive Adequacy Risk** | 1 / 39 | **2.56%** | **`[0.065%, 13.48%]`** | Heterogeneous pool (30 Class A + 8 Sine + 1 Expo) |
| **Class C Valid FCI** | 1 / 20 | **5.00%** | **`[0.127%, 24.87%]`** | Only 2 valid Class C families (10 Porous excluded as `NF`) |
