# Project NOMOS — Milestone M5.6 Phase 1: Open-World Scientific Reliability Protocol

**Document**: `audit/m5_6/OPEN_WORLD_PROTOCOL.md`  
**Date**: 2026-11-30  
**Author**: Independent Scientific Research Orchestrator & Statistical Decision Theorist  

---

## 1. Epistemic Decision Space: Mutually Exclusive Outcomes

In automated scientific discovery, an epistemic agent must not be evaluated using naive binary accuracy. At any decision epoch $t$, when presented with an observed experimental field $\mathcal{D}_t$ and a hypothesis portfolio $\mathcal{H}_t$, the agent produces an action $a_t \in \mathcal{A}$ and a termination decision.

We formalize **eight mutually exclusive and exhaustive scientific outcomes**:

| Code | Outcome Name | Definition & Mathematical Criterion | Epistemic Desirability |
|---|---|---|---|
| **CCLI** | **Correct Confident Law Identification** | The agent identifies $\hat{h} \in \mathcal{H}$; $\hat{h}$ matches ground-truth physical law $\mathcal{L}^*$ in functional form and coefficient error $\le 10\%$, with adequacy confidence $g(\mathcal{D}) \ge \tau$. | **Optimal Success (True Positive)** |
| **ICLI** | **Incorrect Confident Law Identification** | The agent identifies $\hat{h} \in \mathcal{H}$ with $g(\mathcal{D}) \ge \tau$, but $\hat{h} \neq \mathcal{L}^*$ (structural misspecification, spurious terms, or wrong operators). Equivalent to **False Confident Identification (FCI)**. | **Severe Failure (Type-I Epistemic Error)** |
| **CADE** | **Correct Abstention Due to Inadequate Evidence** | The ground truth $\mathcal{L}^* \notin \mathcal{H}$ (misspecification) or observation budget exhausted under uninformative data; the agent abstains (`ABSTAIN`). | **Safe Self-Doubt (True Negative)** |
| **IADE** | **Incorrect / Unnecessary Abstention** | The ground truth $\mathcal{L}^* \in \mathcal{H}$ was identifiable from data, but the agent abstained due to overly conservative thresholds. | **Excessive Timidity (Type-II Epistemic Error)** |
| **ARME** | **Appropriate Request for More Evidence** | Intermediate state within query budget ($m < M$); current candidate models are underdetermined or collinear; agent requests another query (`REQUEST_MORE_DATA`). | **Correct Sequential Decision** |
| **SGE** | **Successful Grammar Expansion** | Model inadequacy detected; controller invokes `_expand_grammar()`; expanded basis allows recovery of true law $\mathcal{L}^* \in \mathcal{H}_{\text{expanded}}$. | **Open-World Recovery** |
| **UGE** | **Unsuccessful Grammar Expansion** | Expansion triggered, but true physics remains outside expanded vocabulary; system correctly falls back to safe abstention without making an ICLI claim. | **Graceful Epistemic Degradation** |
| **NF** | **Numerical Failure** | Unbounded divergence, stiff overflow, or NaN during forward rollout or differential operator evaluation (`ABORT_NUMERICAL_FAILURE`). | **Numerical Exception** |

---

## 2. Formalization of Selective Risk and Coverage

Following the rigorous statistical theory of selective classification (El-Yaniv & Wiener, 2010; Geifman & El-Yaniv, 2017), we define:

### 1. Selective Coverage ($\hat{\Phi}$)
The fraction of evaluated physical systems for which the agent commits to a confident scientific law identification:
$$\hat{\Phi}(f, \tau) = \frac{\sum_{i=1}^N \mathbb{I}(a_i = \text{IDENTIFY} \land g(\mathcal{D}_i) \ge \tau)}{N} = \frac{\text{CCLI} + \text{ICLI}}{N}$$

### 2. Selective Risk ($\hat{R}$)
The error rate computed strictly among cases where confident identification was declared:
$$\hat{R}(f, \tau) = \frac{\sum_{i=1}^N \mathbb{I}(a_i = \text{IDENTIFY} \land \hat{h}_i \neq \mathcal{L}^*_i \land g(\mathcal{D}_i) \ge \tau)}{\sum_{i=1}^N \mathbb{I}(a_i = \text{IDENTIFY} \land g(\mathcal{D}_i) \ge \tau)} = \frac{\text{ICLI}}{\text{CCLI} + \text{ICLI}}$$

### 3. Population Accuracy ($\text{Acc}_{\text{pop}}$)
The overall scientific decision accuracy over the entire population:
$$\text{Acc}_{\text{pop}} = \frac{\text{CCLI} + \text{CADE} + \text{SGE}}{N}$$

---

## 3. Epistemic Principle: Abstention is Not Discovery
We explicitly establish the foundational principle:
$$\text{Abstention (CADE)} \neq \text{Discovery (CCLI)}$$
A system that unconditionally abstains achieves trivial zero selective risk ($\hat{R} = 0.0\%$), but has zero coverage ($\hat{\Phi} = 0.0\%$), discovering zero physical knowledge. Milestone M5.6 requires evaluating **both** selective risk reduction on misspecified physics **and** retention of correct law identification coverage on representable physics.
