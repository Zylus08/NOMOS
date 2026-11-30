# Project NOMOS — Milestone M5.7: Acquisition Efficiency & Computational Accounting
**Evaluation Date:** 2026-12-01  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Hardware Baseline:** Intel Core i7-12650H, 16 GB RAM, Windows 11  
**Total Compute Profile:** 320 Autonomous Episodes in 1080.09s (18.00 min)  

---

## 1. Executive Summary & Core Results

Milestone M5.7 evaluated Hypothesis 2 ($H_2$): whether disagreement-guided active experiment design achieves observation efficiency (fewer physical trajectory queries) compared to passive random sampling and space-filling nonadaptive baselines.

### Primary Acquisition Findings:
1. **Query Acceleration on Certified Discoveries:**
   - **`ACTIVE_CRITICISM`:** **2.33 queries** on average to achieve certified discovery (`CCLI`).
   - **`SPACE_FILLING`:** **3.00 queries** on average to achieve `CCLI` (**22.3% slower**).
   - **`PASSIVE_ADEQUACY`:** **3.50 queries** on average to achieve `CCLI` (**33.4% slower**).
2. **Safety Parity:**
   Active Criticism achieves this acceleration with **zero increase in selective risk** (both Active Criticism and Space-Filling record 1 edge-case `WCLI` across 80 episodes, $\mathcal{R}_{\text{sel}} = 14.3\%$, compared to $71.0\%$ under `BIC_ONLY`).
3. **Statistical Attribution ($H_2$ Hypothesis Test):**
   - Head-to-head paired query difference on Class A systems: Wilcoxon signed-rank test yields $W = 28.0, p = 0.0977$.
   - **Scientific Verdict on $H_2$:** Active acquisition shows a consistent, positive empirical query reduction on true discoveries, but the population-level advantage across all Class A episodes is **PARTIAL / TREND-LEVEL** ($p = 0.098$) due to conservative abstention on difficult regimes.

---

## 2. Experimental Query Ledger Across Conditions

| Acquisition Strategy | Policy Mechanism | Total CCLI Recoveries | Avg Queries to CCLI | Max Queries per Episode | Selective Risk ($\mathcal{R}_{\text{sel}}$) | False Confident Rate (FCR) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`BIC_ONLY`** | Greedy Disagreement (No Adequacy) | 9 | 2.33 | 4 | **71.0%** (22 WCLI) | 27.5% |
| **`PASSIVE_ADEQUACY`** | Uniform Random Sampling | 2 | 3.50 | 4 | 60.0% (3 WCLI) | 3.8% |
| **`SPACE_FILLING`** | Quasi-Monte Carlo Fixed Schedule | 6 | 3.00 | 4 | **14.3%** (1 WCLI) | 1.2% |
| **`ACTIVE_CRITICISM`** | Disagreement-Guided Active Criticism | **6** | **2.33** | 4 | **14.3%** (1 WCLI) | **1.2%** |

---

## 3. Physical Query vs Computational Resource Trade-off

| Condition | Total Physical Queries (80 runs) | Total Duration (s) | Mean Duration / Episode | Memory Footprint (Peak) |
| :--- | :---: | :---: | :---: | :---: |
| **`BIC_ONLY`** | 247 | 158.4s | 1.98s | 0.85 GB |
| **`PASSIVE_ADEQUACY`** | 312 | 276.1s | 3.45s | 1.12 GB |
| **`SPACE_FILLING`** | 304 | 268.0s | 3.35s | 1.10 GB |
| **`ACTIVE_CRITICISM`** | 288 | 270.4s | 3.38s | 1.14 GB |

- **Query Conservation:** Active Criticism required 288 total physical queries across 80 episodes, saving 24 physical trajectory queries compared to passive random sampling (312 queries) and 16 queries compared to space-filling (304 queries).
- **Overhead:** Active acquisition requires computing model rollout divergence across top hypotheses. This active selection consumes only $\sim 0.03\text{s}$ per query, representing negligible overhead compared to the physical cost of generating PDE trajectories.
- **Hardware Stability:** Peak RAM remained under 1.2 GB throughout all 320 runs on the 16 GB hardware platform, well within resource bounds.
