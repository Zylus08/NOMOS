# PROJECT NOMOS — MILESTONE M5.4 PREREGISTRATION MANIFEST
## Confirmatory Research Study Preregistration

**Registration Timestamp:** 2026-11-28T22:06:00+05:30  
**Principal Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Auditing Entity:** Independent Scientific Review Commission & Statistical Methodologist  
**Status:** **LOCKED & FROZEN PRIOR TO CONFIRMATORY STUDY EXECUTION**  

---

### 1. Primary Research Hypotheses

We preregister two distinct, non-overlapping confirmatory hypotheses:

#### Hypothesis 1 (H1: Acquisition Generalization)
> **Statement:** Disagreement-guided experiment selection improves strict Tier~1 governing-law identification relative to strong nonadaptive experimental design under matched observation budgets ($B \le 4$), after removing candidate-pool ordering bias.
>
> **Null Hypothesis ($H_{0, 1}$):** Under randomized candidate-pool ordering and strong space-filling nonadaptive schedules, the marginal probability of strict Tier 1 recovery under greedy disagreement active learning is less than or equal to that under strong nonadaptive design:
> $$H_{0, 1}: p_{\text{active}} \le p_{\text{nonadaptive}}$$
> **Alternative Hypothesis ($H_{1, 1}$):**
> $$H_{1, 1}: p_{\text{active}} > p_{\text{nonadaptive}}$$
> **Primary Endpoint:** Strict Tier 1 Recovery Rate ($\text{Rec}_{\text{T1}}$).

#### Hypothesis 2 (H2: Scientific Falsification & Confidence Calibration)
> **Statement:** Disagreement-guided acquisition reduces the rate of incorrect confident identification relative to nonadaptive design when observations are structurally ambiguous or degenerate.
>
> **Null Hypothesis ($H_{0, 2}$):** Under structural ambiguity, the rate of false confident identification under active acquisition is greater than or equal to that under nonadaptive design:
> $$H_{0, 2}: \text{FCI}_{\text{active}} \ge \text{FCI}_{\text{nonadaptive}}$$
> **Alternative Hypothesis ($H_{1, 2}$):**
> $$H_{1, 2}: \text{FCI}_{\text{active}} < \text{FCI}_{\text{nonadaptive}}$$
> **Primary Endpoint:** False Confident Identification Rate ($\text{FCI}$).

---

### 2. Operational Definitions of Endpoints

1. **Strict Tier 1 Recovery ($\text{Rec}_{\text{T1}}$):**
   - Binary indicator $Y_i \in \{0, 1\}$.
   - $Y_i = 1$ if and only if:
     1. Exact operator support match (zero spurious terms, zero missing terms).
     2. Maximum relative parameter error $\max_j |\hat{\theta}_j - \theta_j^*| / |\theta_j^*| \le 0.10$ ($10\%$).
     3. Identification confirmed by stopping auditor (`status == IDENTIFIED`).
2. **False Confident Identification ($\text{FCI}$):**
   - Binary indicator $F_i \in \{0, 1\}$.
   - $F_i = 1$ if the controller terminates with status `IDENTIFIED`, but the identified equation has incorrect operator support OR parameter error $> 0.25$.
3. **Scientifically Justified Abstention ($\text{Abs}$):**
   - Controller terminates with `MULTIPLE_PLAUSIBLE_LAWS`, `INSUFFICIENT_EXCITATION`, `NONIDENTIFIABLE`, or `BUDGET_EXHAUSTED`.
4. **Secondary Efficiency Endpoints:**
   - Observation Queries to Termination ($Q \le 4$).
   - Acquisition Wall-Clock Time ($\text{sec}$).
   - Total Compute Time ($\text{sec}$).

---

### 3. Statistical Testing & Multiplicity Control

1. **Test Statistic:** Exact two-sided McNemar binomial test on matched pairs:
   $$p = 2 \times \sum_{k=0}^{\min(b, c)} \binom{b + c}{k} 0.5^{b + c}$$
   where $b$ is the count of pairs where Active succeeded and Baseline failed, and $c$ is the count of pairs where Baseline succeeded and Active failed.
2. **Confidence Intervals:** Newcombe Method 10 score intervals for paired risk difference:
   $$\text{95\% CI for } (\hat{p}_{\text{active}} - \hat{p}_{\text{baseline}})$$
3. **Multiplicity Correction:** Family-Wise Error Rate (FWER) controlled at $\alpha = 0.05$ via the step-down **Holm–Bonferroni procedure**:
   - Primary endpoints ranked: $p_{(1)} \le p_{(2)}$.
   - Reject $H_{0, (1)}$ if $p_{(1)} < 0.05 / 2 = 0.025$.
   - Reject $H_{0, (2)}$ if $p_{(2)} < 0.05 / 1 = 0.050$.

---

### 4. Three-Stage Study Design & Compute Budget

- **Stage A (Pilot):** 1 seed across systems to verify interfaces, candidate pools, and numerical stability.
- **Stage B (Exploratory):** Pool size scaling ($K \in \{4, 8, 16, 32\}$) and baseline policy comparisons across 2 seeds.
- **Stage C (Confirmatory):** Frozen benchmark matrix across 5 physical systems $\times$ 4 noise levels $\times$ 5 registered seeds ($N = 100$ matched pairs per comparison).
- **Execution Invariant:** No confirmatory hyperparameters or benchmark pools may be altered after accessing confirmatory outcomes.
