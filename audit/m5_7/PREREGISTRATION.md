# Project NOMOS — Milestone M5.7: Preregistration Protocol
**Registration Timestamp:** 2026-12-01T00:32:00Z  
**Principal Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Repository State:** `604bdb57b8697e57261dfa46bd2e7e154391f523`  
**Registry Type:** Open-World Independent Benchmark Preregistration  

---

## 1. Context & Research Objectives

Project NOMOS has developed a framework for closed-loop active physical discovery that combines sparse differential regression, disagreement-guided experimental acquisition, and absolute model-adequacy criticism.
Milestone M5.6.2 established that under strict adequacy gating, false confident identification was eliminated on historical development benchmarks.
However, because those benchmarks were repeatedly observed during development, this study preregisters a formal confirmatory benchmark across 8 newly constructed, independent physical systems.

The core scientific purpose is to evaluate whether NOMOS reliably separates trustworthy scientific discovery from justified scientific self-doubt when confronting unknown physical phenomena.

---

## 2. Preregistered Hypotheses

### Hypothesis 1 (H1: Safety & False Discovery Elimination)
> **Statement:** Absolute model-adequacy testing significantly reduces the False Confident Identification (FCI) rate compared to conventional Bayesian Information Criterion (BIC-only) selection across independent physical PDE families without destroying true recovery on representable systems.
> - **Operational metric:** Selective risk $\mathcal{R}_{\text{sel}} = \frac{\text{WCLI}}{\text{CCLI} + \text{WCLI}}$ and total false discovery count.
> - **Pre-declared Test:** Two-sided exact McNemar test comparing paired FCI events between BIC-only and Active Criticism across all 80 episodes.
> - **Threshold of Significance:** $\alpha = 0.01$.

### Hypothesis 2 (H2: Active Observation Efficiency)
> **Statement:** Disagreement-guided active experiment design reaches confident physical identification in fewer physical trajectory queries than passive random sampling and space-filling nonadaptive baselines on representable systems, with zero increase in selective risk.
> - **Operational metric:** Total physical trajectory queries to certification $\bar{B}_{\text{queries}}$.
> - **Pre-declared Test:** Wilcoxon signed-rank test on paired query counts for representable systems reaching CCLI.
> - **Threshold of Significance:** $\alpha = 0.05$.

---

## 3. Independent Benchmark Physical Families (80 Episodes)

The confirmatory benchmark consists of 8 distinct physical PDE families, evaluated over 10 distinct initial conditions and random seeds per family ($8 \times 10 = 80$ episodes). None of these families were used to tune adequacy thresholds or grammar rules in M5.6.2.

| Family ID | Physical Name | Governing Equation | Physical Class | Representability ($\mathcal{G}_{\text{std}}$) |
| :---: | :--- | :--- | :--- | :---: |
| **FAM-1** | Allen–Cahn | $u_t = 0.05 u_{xx} + u - u^3$ | Phase Separation | Class A (Representable) |
| **FAM-2** | Fisher–KPP Modified | $u_t = 0.10 u_{xx} + u - 2u^2 + u^3$ | Front Propagation | Class A (Representable) |
| **FAM-3** | Swift–Hohenberg | $u_t = -0.5 u - 2 u_{xx} - u_{xxxx} - u^3$ | Pattern Formation | Class A (Representable) |
| **FAM-4** | Viscous Conservation Law | $u_t - e^{-u} u_x = 0.05 u_{xx}$ | Exponential Flux | Class B (Unrepresentable) |
| **FAM-5** | Variable-Coeff Diffusion | $u_t = 0.10 u_{xx} - 0.5 \sin(x) u_x$ | Inhomogeneous Media | Class B (Unrepresentable) |
| **FAM-6** | Hidden-Inhibitor System | $u_t = 0.10 u_{xx} + u - \frac{1}{3} u^3 - v$ | Partially Observed | Class B (Unrepresentable) |
| **FAM-7** | Sine-Diffusion | $u_t = 0.10 u_{xx} - \sin(u)$ | Transcendental | Class B $\to$ Exp $\to$ A |
| **FAM-8** | Cahn–Hilliard 1D | $u_t = -0.01 u_{xxxx} + 3 u^2 u_{xx} + 6 u (u_x)^2 - u_{xx}$ | Conserved Phase Field | Class B (High Order Nonlin) |

---

## 4. Evaluated Experimental Conditions

Each of the 80 episodes is subjected to 4 strictly matched experimental conditions:
1. **Condition 1: BIC-Only Baseline (`BIC_ONLY`)**
   Standard sparse regression selecting the lowest BIC candidate model. No adequacy auditing; unconditional certification of the argmin BIC model.
2. **Condition 2: Passive NOMOS Adequacy (`PASSIVE_ADEQUACY`)**
   Full 5-point model-adequacy gating, but trajectory queries are drawn uniformly at random from the candidate pool.
3. **Condition 3: Active NOMOS Criticism (`ACTIVE_CRITICISM`)**
   Full 5-point model-adequacy gating combined with active disagreement-guided query selection.
4. **Condition 4: Space-Filling Nonadaptive Baseline (`SPACE_FILLING`)**
   Full 5-point model-adequacy gating with deterministic Sobol space-filling trajectory queries.

Total confirmatory experiments: $80 \times 4 = 320$ runs.

---

## 5. Decision Rules & Mutually Exclusive Outcomes

For every run, the decision is classified into exactly one mutually exclusive category:
- **`CCLI` (Correct Confident Law Identification):** The learner certified a model whose active operator support and coefficient vector match ground truth within 10% relative error, passing all adequacy gates.
- **`WCLI` (Wrong Confident Law Identification / FCI):** The learner certified a model whose support or coefficients do NOT match ground truth. This is a scientific false positive.
- **`UGE` (Unrepresented / Genuine Inadequacy / Correct Abstention):** The learner correctly abstained because the system was unrepresentable or data was inadequate.
- **`NF` (Numerical Failure):** The numerical solver diverged or exceeded overflow bounds.
- **`NS` (Numerical Invalidation):** Spatial/temporal grid resolution inadequate for reliable estimation.
- **`CI` (Convergence Incomplete):** Budget exhausted without either certification or definitive rejection.

---

## 6. Primary and Secondary Endpoints

- **Selective Risk:**
  $$\mathcal{R}_{\text{sel}} = \frac{\sum \text{WCLI}}{\sum \text{CCLI} + \sum \text{WCLI}}$$
- **False Confident Rate:**
  $$\text{FCR} = \frac{\sum \text{WCLI}}{N_{\text{total}}}$$
- **Coverage:**
  $$\mathcal{C} = \frac{\sum \text{CCLI} + \sum \text{WCLI}}{N_{\text{total}}}$$
- **Query Efficiency:**
  $$\bar{B}_{\text{certified}} = \frac{1}{|\text{CCLI}|} \sum_{i \in \text{CCLI}} B_i$$

---

## 7. Blinding and Oracle Isolation Protocol

- The Learner agent and controller have zero access to the simulator's internal governing equations, symbolic names, or ground-truth coefficient vectors.
- All trajectory data is passed strictly via numerical `SpatiotemporalField` objects.
- Evaluation metrics (`CCLI`, `WCLI`, `UGE`) are computed exclusively by an isolated offline Evaluator after the episode terminates.
- Post-expansion validation queries MUST be independent trajectories and consume from the episode query budget.
