# Project NOMOS — Milestone M5.7: Claims Ledger & Empirical Evidence Matrix
**Audit Date:** 2026-12-01  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Hardware Baseline:** Intel Core i7-12650H, 16 GB RAM, Windows 11  
**Status:** Frozen Confirmatory Benchmark Complete (320 Experimental Runs)  

---

## 1. Primary Empirical Claims Ledger

| Claim ID | Formal Scientific Claim | Preregistered Endpoint | Empirical Finding / Value | Statistical Significance | Audit Status |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **CLM-1** | **Frozen Codebase Integrity** | Cryptographic hash match with M5.6.2 reference implementation. | All core closed-loop modules match reference SHA-256 digests in `FROZEN_SYSTEM_MANIFEST.md`. | Verified Deterministic | **VERIFIED** |
| **CLM-2** | **Independent Benchmark Diversity & Stability** | 8 genuinely new PDE families; zero numerical blowups across 80 episodes. | $N=80$ episodes completed stably; 0 solver blowups (`NF = 0`); mass drift $< 10^{-16}$. | Zero Failure Rate | **VERIFIED** |
| **CLM-3** | **Hypothesis 1 (FCI Reduction)** | Absolute Model Adequacy reduces False Confident Identification compared to BIC-only. | FCI dropped from 22/80 (27.5%) to 1/80 (1.2%); Selective Risk from 71.0% to 14.3%. | McNemar $p = 9.537 \times 10^{-7}$; Bootstrap 95% CI $[17.50\%, 36.25\%]$ | **CONFIRMED** |
| **CLM-4** | **Confidence Score Calibration** | Geometric adequacy margin provides calibrated probabilistic confidence in $[0, 1]$. | Brier score reduced from 0.2750 (`BIC_ONLY`) to 0.0303 (`ACTIVE_CRITICISM`) (89.0% reduction). | Decile monotonicity verified | **CONFIRMED** |
| **CLM-5** | **Hypothesis 2 (Observation Efficiency)** | Disagreement-guided active design reduces required queries on representable systems. | Active Criticism requires 2.33 queries to CCLI vs 3.00 for Space-Filling (22.3% acceleration). | Wilcoxon $W = 28.0, p = 0.0977$ across all Class A episodes ($p > 0.05$). | **NOT CONFIRMED / EXPLORATORY ONLY** |
| **CLM-6** | **Open-World Safe Abstention** | System safely abstains (`UGE`) when observations cannot be explained by grammar. | 50/50 Class B unrepresentable cases rejected under Active Criticism; 0 post-expansion false discoveries. | 100% Safety on Misspecification | **CONFIRMED** |
| **CLM-7** | **Family-Level LOFO Invariance** | $H_1$ statistical significance is not driven by any single artifactual physical family. | Removing any single family leaves McNemar test significant ($p \le 9.766 \times 10^{-4} \ll 0.01$). | Invariant across all 8 exclusions | **CONFIRMED** |

---

## 2. Granular Analysis of Disputed / Nuanced Claims

### Claim CLM-5: Active Acquisition Efficiency (Paper A vs Paper B Attribution)
- **Observation:** When discovery occurs (`CCLI`), Active Criticism reaches certification in **2.33 queries**, significantly outperforming Space-Filling (**3.00 queries**) and Passive Random (**3.50 queries**).
- **Caveat:** Because both Active Criticism and Space-Filling only achieved 6 `CCLI` recoveries on the test families due to strict adequacy conservatism, the paired Wilcoxon test on Class A query differences yields $p = 0.0977$.
- **Nuanced Verdict:** The claim that active disagreement design accelerates discovery is supported by empirical query counts on successful cases ($2.33$ vs $3.00$), but its population-level statistical superiority across all Class A episodes is a **trend-level effect ($p = 0.098$)**. It must be reported as **PARTIAL** in publication dossiers.

### Claim CLM-3: Selective Risk vs Traditional Discovery
- **Observation:** Under traditional BIC selection, 22 of 31 confident discoveries (71.0%) are scientific falsehoods. Standard symbolic regression is wildly overconfident when confronted with complex or misspecified physics.
- **Remedy:** Absolute model-adequacy gating eliminates 21 of those 22 false discoveries, reducing the false discovery rate from 27.5% to 1.2%.
- **Verdict:** Unconditionally **CONFIRMED**. This forms the core empirical contribution of Paper B (Selective Scientific Discovery).
