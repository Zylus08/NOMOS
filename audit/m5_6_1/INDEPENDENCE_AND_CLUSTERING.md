# Project NOMOS — Milestone M5.6.1: Independent-Unit Analysis & Statistical Clustering

**Document**: `audit/m5_6_1/INDEPENDENCE_AND_CLUSTERING.md`  
**Date**: 2026-11-30  

---

## 1. Hierarchy of Experimental Units

In computational PDE discovery, treating $80$ episodes as $80$ independent physical systems is statistically invalid. The true hierarchy of units in M5.6.1 is:

1. **Physical-System Family ($N_{\text{families}} = 8$, or $7$ numerically valid)**: The highest-level independent unit (e.g., KdV vs Burgers vs Exponential Combustion). Each family has a distinct governing-equation structure.
2. **Governing-Equation Structure & Parameter Configuration ($N_{\text{configs}} = 8$)**: Fixed PDE coefficients per family in the primary benchmark (e.g., $\nu=0.1$ for Burgers).
3. **Initial Condition Pool ($4$ per family)**: Deterministic wave/pulse profiles shared across seeds within a family.
4. **Random Seed & Noise Realization ($10$ per family)**: Only observation noise ($\sigma=0.01$) and acquisition tie-breaking vary across the 10 seeds within a family. Thus, episodes within a family are **positively intra-cluster correlated**.

---

## 2. Audit of the M5.6 Clopper–Pearson `[0.00%, 8.81%]` Claim

M5.6 quoted a 95% Clopper–Pearson interval of $[0.00\%, 8.81\%]$ from $0/40$ observed errors.
- **Validity Conditions**: The Clopper–Pearson exact binomial interval assumes **40 independent and identically distributed (i.i.d.) Bernoulli trials**.
- **Violation in M5.6**: Those 40 episodes came from only **4 physical families** ($10$ noise seeds each). Under intra-family clustering (where if a model fails on one noise seed, it often fails or succeeds similarly on all 10 seeds), the **effective sample size ($N_{\text{eff}}$)** is closer to $4$–$10$ than $40$, making $[0.00\%, 8.81\%]$ **anti-conservative** (too narrow).
- **Real M5.6.1 Observation**: Furthermore, real execution in M5.6.1 did **not** yield $0/40$; it yielded **$1/20$ valid Class C ICLI** (`m561_expo_303`, 5.0%), or **$1/40$** across Class B+C valid non-Tier-1 ($2.5\%$), or **$1/38$** selective risk ($2.63\%$).

---

## 3. Cluster-Aware & Family-Level Sensitivity Analysis

Treating each of the $7$ valid physical families as the independent unit:
- **FCI Rate by Family (M5.4 vs M5.6.1)**:
  - Class A (3 families): $0/10, 0/10, 0/10 \to 0/10, 0/10, 0/10$ ($\Delta = 0.0\%$)
  - Sine-Diffusion: $10/10 \to 0/10$ ($\Delta = -100.0\%$)
  - Rational-Kinetics: $10/10 \to 0/10$ ($\Delta = -100.0\%$)
  - Exponential Combustion: $0/10 \to 1/10$ ($\Delta = +10.0\%$)
  - FitzHugh-Nagumo: $0/10 \to 0/10$ ($\Delta = 0.0\%$)
- **Family-Level Summary**:
  - Out of 4 non-Class-A valid families, M5.6.1 dramatically reduced FCI in **2 families** (Sine, Rational: $-100\%$), matched M5.4 at $0\%$ in **1 family** (FHN), and had 1 false identification ($+10\%$) in **1 family** (Exponential Combustion, due to Tier-2 over-parameterized expansion).
  - With only $N_{\text{families}} = 7$ valid clusters (and $4$ misspecified clusters), cluster-level $p$-values have inherently low power; episode-level paired McNemar ($b=20, c=1$, two-sided exact $p = 2.09 \times 10^{-5}$) measures **within-benchmark decision consistency**, not generalization to $80$ independent universes.
