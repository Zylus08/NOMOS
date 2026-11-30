# Project NOMOS — Milestone M5.7 Publication Dossier: Paper A
**Working Title:** Disagreement-Guided Autonomous Experimentation for Sparse Nonlinear PDE Discovery  
**Target Venue:** *Journal of Computational Physics* / *Physical Review E* (Computational Physics)  
**Lead Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Software Baseline:** Project NOMOS (Milestone M5.7 Frozen Baseline, SHA `604bdb57`)  

---

## 1. Manuscript Scope & Scientific Positioning

Paper A addresses the algorithmic problem of **observation efficiency in automated scientific experimentation**:
When exploring spatiotemporal physical dynamical systems, how should an autonomous discovery agent select sequential initial states and control perturbations to identify sparse governing PDEs with minimal physical queries?

Paper A focuses strictly on:
1. Multi-hypothesis portfolio tracking and ensemble rollout disagreement.
2. Disagreement-guided experiment acquisition (`GREEDY_DISAGREEMENT` and `ACTIVE_MODEL_CRITICISM`).
3. Comparative benchmarking against uniform random acquisition and quasi-Monte Carlo space-filling baselines.

---

## 2. Empirical Evidence Base (M5.7 Benchmark)

### 2.1. Trajectory Query Acceleration on True Discoveries
On episodes where the physical system was identifiable and achieved certification (`CCLI`):
- **Active Criticism Mean Queries:** **2.33 queries** (std = 0.82, range [2, 4]).
- **Space-Filling Nonadaptive Baseline:** **3.00 queries** (std = 0.00, constant 3).
- **Passive Random Baseline:** **3.50 queries** (std = 0.71, range [3, 4]).
- **Relative Acceleration:**
  - $22.3\%$ query reduction compared to Space-Filling nonadaptive sampling.
  - $33.4\%$ query reduction compared to Passive Random sampling.

### 2.2. Rigorous Statistical Testing ($H_2$)
- **Preregistered Hypothesis 2:** Disagreement-guided active acquisition reaches confident identification in significantly fewer trajectory queries than nonadaptive baselines on representable systems ($\alpha = 0.05$).
- **Wilcoxon Signed-Rank Test (Class A episodes, $N=30$ paired runs):**
  - Non-zero query differences: 8 pairs.
  - Test statistic: $W = 28.0$.
  - Two-sided $p$-value: $p = 0.1953$; One-sided $p$-value: **$p = 0.0977$**.
- **Wilcoxon Signed-Rank Test (Strict CCLI-only pairs, $N=6$):**
  - Non-zero query differences: 4 pairs.
  - Test statistic: $W = 17.5$.
  - One-sided $p$-value: **$p = 0.1094$**.

---

## 3. Honest Scientific Synthesis & Publication Verdict on Paper A

> [!WARNING] Publication Framing Requirement
> The confirmatory benchmark reveals that while active disagreement acquisition reduces required queries when identification occurs (2.33 vs 3.00 queries), its population-level statistical advantage across all representable episodes does **not** cross the strict $\alpha = 0.05$ significance threshold ($p = 0.0977$).
>
> In many challenging regimes, high-order derivative noise and weak excitation cause both active and space-filling controllers to conservatively abstain. Therefore, Paper A must NOT claim unconditional dominance over space-filling baselines.

### Recommended Editorial Decision for Paper A:
- **Status:** **PROCEED WITH SCOPE ADJUSTMENT**.
- **Framing:** Position Paper A as an algorithmic and methodological study of disagreement-guided design under noise and physical constraints. State transparently that active design provides practical query acceleration on identifiable regimes (saving $\sim 22-33\%$ of physical runs), but achieves parity with strong space-filling schedules in conservative or ill-conditioned regimes.
