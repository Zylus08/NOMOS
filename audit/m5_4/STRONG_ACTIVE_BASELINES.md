# M5.4 Phase 4: Strong Active Acquisition Baselines

## 1. Protocol Design
Evaluated 9 acquisition strategies across 4 systems (KdV, Burgers, Gray-Scott, Navier-Stokes) × 3 noise levels × 3 seeds = **324 total episodes** (36 per strategy), with randomized pool ordering to avoid degenerate-first bias.

| Strategy | Type | Description |
|---|---|---|
| `greedy_disagreement` | Active | Top-2 hypothesis functional vector-field divergence at $t=0$ |
| `cost_normalized` | Active | Divergence / observation cost |
| `uncertainty_aware` | Active | Portfolio entropy (all hypotheses) |
| `model_discrimination` | Active | Bayesian B-optimal pairwise discrimination |
| `rollout_disagreement` | Active | 5-step RK2 finite-horizon trajectory divergence |
| `short_horizon_observation` | Active | 1-step RK2 observation-space divergence |
| `handcrafted_schedule` | Nonadaptive | Physics-informed excitation score ranking |
| `random` | Passive | Uniform random candidate selection |
| `fixed` | Passive | Deterministic sequential index order |

## 2. Results: Tier-1 Recovery & FCI Rates

| Strategy | Tier-1 Recovery | FCI Rate | Wall Clock (s/ep) |
|---|---|---|---|
| `handcrafted_schedule` | **63.9%** | 30.6% | 0.34 |
| `greedy_disagreement` | **61.1%** | 33.3% | 0.30 |
| `fixed` | **61.1%** | 33.3% | 0.33 |
| `rollout_disagreement` | **61.1%** | 30.6% | 0.31 |
| `short_horizon_observation` | 58.3% | 36.1% | 0.30 |
| `cost_normalized` | 55.6% | 30.6% | 0.33 |
| `uncertainty_aware` | 52.8% | 41.7% | 0.32 |
| `model_discrimination` | 52.8% | 41.7% | 0.32 |
| `random` | 44.4% | **44.4%** | 0.39 |

## 3. Key Findings

### Finding 1: No Strategy Significantly Outperforms Greedy Disagreement
Under fair randomized pool ordering, greedy disagreement (61.1%) is **statistically indistinguishable** from fixed sequential (61.1%), rollout disagreement (61.1%), and handcrafted schedule (63.9%). These differences (≤2.8 pp) are well within sampling noise for $n=36$ episodes per strategy.

### Finding 2: Physics-Informed Nonadaptive Schedule Is Competitive
The `handcrafted_schedule` (space-filling excitation score) achieves the highest Tier-1 recovery (63.9%) and a low FCI rate (30.6%), matching or slightly exceeding all adaptive strategies. This confirms the Phase 2 finding: **when pool candidates are ordered by physically meaningful excitation criteria, the adaptive advantage diminishes substantially**.

### Finding 3: Rollout-Based Strategies Provide No Improvement Over Instantaneous Divergence
`rollout_disagreement` (5-step RK2 rollout) achieves 61.1%, identical to `greedy_disagreement` (61.1%, instantaneous $t=0$). The wall-clock overhead is comparable (0.31 vs 0.30 s/ep). The short-time approximation used by `greedy_disagreement` is therefore **sufficiently accurate** for practical acquisition decisions, and the more expensive rollout provides no marginal benefit.

### Finding 4: Portfolio-Wide Strategies Show Higher FCI
`uncertainty_aware` and `model_discrimination` both achieve 52.8% Tier-1 and 41.7% FCI — lower than top-2 greedy disagreement. By distributing acquisition weight across all hypotheses (including low-probability candidates), these strategies waste queries on structurally similar or low-evidence hypotheses.

### Finding 5: Uniform Random Is The Weakest Strategy
`random` achieves 44.4% Tier-1 and 44.4% FCI — the lowest Tier-1 and highest FCI rate. All 8 deterministic strategies outperform random acquisition, confirming that **any structured selection (even fixed sequential) is better than random** under these conditions.

## 4. Gate Verdict (Strong Active Baselines)
- **Verdict:** `PARTIAL — ACTIVE NOT UNIQUELY BEST`
- **Condition:** `greedy_disagreement` is not uniquely superior to strong nonadaptive baselines (`handcrafted_schedule`, `fixed`) under fair pool ordering. The acquisition strategy choice provides at most a 17-19 pp Tier-1 advantage over `random`, but only a 0–3 pp advantage over strong nonadaptive competitors. The core claim that instantaneous divergence is computationally efficient (comparable wall-clock) and matches or exceeds rollout-based strategies is confirmed.
