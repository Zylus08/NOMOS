# Project NOMOS — Milestone M5.6.1: Evaluation Population & Denominator Reconciliation

**Document**: `audit/m5_6_1/POPULATION_DENOMINATORS.md`  
**Date**: 2026-11-30  

---

## 1. Reconciliation of All Evaluation Populations Across M5.5.1, M5.6, and M5.6.1

Every experimental cohort in the repository is strictly separated below so no denominators are ever conflated:

| Cohort / Dataset | Physical Families | Episodes | Budget / Acquisition | Confidence Thresh | Purpose & Valid Denominator |
|---|---|---|---|---|---|
| **M5.5.1 Confirmatory Study** (`audit/m5_5_1/PAIRED_OUTCOMES.csv`) | 5 families (KdV, Burgers, FHN, Rational, Sine) | 50 pairs (100 runs) | $M=4$, Passive Adequacy vs M5.4 | $\tau=0.0$ (default) | 30 misspecified pairs ($20/30 \to 10/30$ FCI); 20 representable pairs ($9/20$ Tier-1). |
| **M5.5.1 Active Falsification** (`audit/m5_5/ACTIVE_MODEL_CRITICISM_RESULTS.csv`) | 3 misspecified families (FHN, Rational, Sine) | 30 episodes | $M=4$, Active Criticism | $\tau=0.0$ | $0/30$ FCI under high-amplitude excitation. |
| **M5.6.1 Authoritative Challenge** (`audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv`) | 8 families (KdV, Burgers, NWS, Sine, Rational, Exponential, Porous, FHN) | 80 pairs (160 runs) | $M=4$, Active Criticism vs M5.4 | $\tau=0.0$ (and $\tau$ sweep) | Full 8-family real closed-loop benchmark: $N=80$ total, $N_{\text{valid}}=70$ (10 Porous `NF`). |
| **M5.6.1 Class A (Representable T1)** | KdV, Burgers, NWS | 30 pairs | $M=4$ | $\tau=0.0$ | $30/30$ CCLI (100% Tier-1 retention). |
| **M5.6.1 Class B (Expandable T2)** | Sine-Diffusion, Rational-Kinetics | 20 pairs | $M=4$ | $\tau=0.0$ | $7/20$ SGE, $13/20$ IADE, $0/20$ ICLI (vs $20/20$ ICLI in M5.4). |
| **M5.6.1 Class C (Unrepresentable)** | Exponential, Porous Medium, FHN | 30 pairs ($20$ valid) | $M=4$ | $\tau=0.0$ | $19/20$ UGE, $1/20$ ICLI (`m561_expo_303`), $10$ `NF` (Porous overflow). |
| **M5.6.1 Passive Adequacy Cohort** (`audit/m5_6_1/PASSIVE_ADEQUACY_EPISODES.csv`) | 7 valid families | 70 episodes | $M=4$, Greedy Disagreement + Adequacy | $\tau=0.0$ | Matched-scenario comparison against Active Criticism on identical 70 valid episodes. |

---

## 2. Explicit Separation Rule
Results from the 50-pair M5.5.1 cohort and the 80-pair M5.6.1 cohort are **never pooled** without explicit stratification because:
1. M5.6.1 adds 3 new physical families (Newell-Whitehead-Segel, Exponential Combustion, Porous Medium).
2. M5.6.1 Class A uses updated candidate pools (e.g. `build_kdv_pool` at $N_x=128$) that yield 10/10 KdV recovery rather than 9/10.
3. Porous Medium in M5.6.1 exhibits 10/10 `NF` due to explicit Euler instability of the M5.6 simulator on steep fronts, requiring both $N=80$ (with `NF`) and $N_{\text{valid}}=70$ reporting.
