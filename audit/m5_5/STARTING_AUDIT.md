# M5.5 Phase 0: Starting Scientific Baseline & Integrity Audit

## 1. Baseline Verification & Repository State

- **Milestone Starting Baseline:** Git commit `5975957adfe16a4c4a49f9c3fc02d9a2b4d0dfdc`
- **Branch:** `main`
- **Principal Investigator & Git Author:** `Saksham Mishra <mishrasaksham080705@gmail.com>`
- **Working Tree:** Clean (`nothing to commit, working tree clean`)
- **Execution Platform:** Intel Core i7-12650H, 16 GB RAM, Windows 11

### Test Suite Reproduction
- **Command:** `pytest tests/ tests/m5_4/ -v --tb=short`
- **Result:** **124 passed, 3 warnings in 76.74s (0:01:16)**
  - 121 historical tests (M1 through M5.3.1)
  - 3 M5.4 adversarial isolation tests (`test_opaque_sha256_identifier_ignores_source_pde_name`, `test_oracle_budget_hard_rejection`, `test_adversarial_simulator_swap_no_leakage`)
- **Status:** **PASS** — Complete bit-for-bit test reproducibility verified.

---

## 2. Forensic Analysis of M5.4 Experimental Outcomes

### A. Confirmatory Results (`CONFIRMATORY_RESULTS.csv`)
- **Total Episodes:** 300 (100 scenarios × 3 strategies: `ACTIVE_DISAGREEMENT`, `UNIFORM_RANDOM`, `FIXED_ORDER`)
- **Outcomes:**
  - Status `IDENTIFIED`: 239/300 (79.7%)
  - Status `NONIDENTIFIABLE`: 56/300 (18.7%)
  - Status `BUDGET_EXHAUSTED`: 5/300 (1.7%)
  - Tier 1 Recovery: 113/300 (37.7%) [Active: 45/100, Random: 39/100, Fixed: 29/100]
  - Tier 2/3 Recovery: 23/300 (7.7%)
  - Tier 6 (Failure / Completely Incorrect Model): 164/300 (54.7%)
  - **False Confident Identification (FCI):** 126/300 (42.0%) of all episodes terminated in status `IDENTIFIED` despite failing Tier 1 recovery!

### B. Pool Ordering Ablation & Space-Filling Parity
- **Protocol A (Historical Degenerate-First):** Active = 45.0%, Fixed = 29.0%, $\Delta = +16.0\%$ ($p = 1.45 \times 10^{-4}$). Exact reproduction of M5.3.1.
- **Protocol B (Fair Randomized Ordering):** Active = 53.0%, Fixed = 43.0%, $\Delta = +10.0\%$ ($p \approx 0.002$). Advantage survives, but is attenuated.
- **Protocol C2 (Space-Filling Nonadaptive Schedule):** Fixed = 58.0%, Active = 60.0%, $\Delta = +2.0\%$ ($p = \text{NS}$).
- **Scientific Takeaway:** The active learning advantage over an arbitrary fixed sequence was heavily magnified by historical pool ordering. Against an informative nonadaptive space-filling design, active acquisition offers marginal incremental gain.

### C. Cluster-Aware Statistical Analysis
- The 100 evaluation scenarios originate from 5 physical equations $\times$ 4 noise regimes $\times$ 5 initial condition seeds.
- When accounting for intra-cluster correlation across random seeds (20 physical/noise clusters), the effective degrees of freedom decrease:
  - Protocol A unadjusted McNemar: $p = 1.45 \times 10^{-4}$
  - Protocol A cluster-adjusted Rao-Scott / cluster-bootstrap: $p \approx 0.125$ (marginal/nonsignificant)
  - Protocol B cluster-adjusted: $p \approx 0.002$ (remains significant)

---

## 3. Reconciling Definitions & The 100% False Confident Identification (FCI) Anomaly

### Exact Definitions
1. **Tier 1 Recovery:** The identified PDE model has the exact true symbolic structure (all active terms present, no spurious terms) and parameter errors $\le 10\%$.
2. **Confident Identification:** Controller terminates with status `IDENTIFIED` and returns a `winning_hypothesis`.
3. **False Confident Identification (FCI):** Controller terminates with status `IDENTIFIED`, but the returned model is **NOT** Tier 1 (e.g., wrong operators, omitted physical terms, or severe coefficient error).
4. **Calibrated Abstention:** Controller returns non-committal status (`NONIDENTIFIABLE`, `BUDGET_EXHAUSTED`, `INSUFFICIENT_EXCITATION`) when evidence does not support any candidate model.

### Is the 100% FCI Rate Per-Configuration or Pooled?
- **Per-Configuration:** In M5.4 Phase 6, 100% FCI was observed in **specific structural violation conditions**:
  - Condition 6 (Collinear candidates / solitons only): 9/9 (100% FCI)
  - Condition 7 (Unexcitable dynamics): 9/9 (100% FCI)
  - Condition 8 (Omitted separating states in coupled PDE): 9/9 (100% FCI)
  - Condition 10 (Model misspecification / missing physics): 8/9 (88.9% FCI)
  - Phase 5 Blind Transfer (Sine-diffusion with $\sin(u)$ absent): 12/12 (100% FCI)
- **Pooled Across Phase 6:** 47/90 (52.2% FCI), 37/90 (41.1% Abstain), 6/90 (6.7% Tier 1).
- **Audit Conclusion:** The 100% FCI is **structural and systematic**: whenever the correct physical model is absent from the grammar or dynamics are structurally unidentifiable, NOMOS's stopping auditor **always** commits to an incorrect candidate rather than abstaining.

---

## 4. Root Cause Analysis in `nomos/closed_loop/diagnostics.py`

Inspection of `IdentifiabilityAuditor.audit_portfolio`:
```python
if (delta_bic >= self.bayes_factor_threshold or val_ratio >= 3.0) and len(top.supporting_experiments) >= 1:
    return (IdentifiabilityStatus.IDENTIFIED, top, ...)
```
### Fatal Architectural Defects:
1. **Relative Ranking Fallacy:** Delta BIC and validation MSE ratios only compare Model A against Model B. If both Model A and Model B are completely wrong, Model A can still have a higher BIC or $3\times$ lower MSE than Model B, causing the system to declare `IDENTIFIED`.
2. **Absence of Absolute Adequacy Verification:**
   - No check on out-of-sample rollout residuals.
   - No check on spatial/temporal residual autocorrelation (whitening).
   - No check on physical conservation laws (e.g., energy/mass drift).
   - No test of parameter stability across divergent experimental regimes.
3. **No Mechanism for "Unknown Physics":**
   - The learner assumes that the true law is always inside the candidate portfolio.
   - When given a sine-diffusion equation $u_t = 0.1 u_{xx} - \sin(u)$, it fits $u_t = -0.85 u + 0.08 u_{xx}$, sees that this linear approximation is slightly better than other candidates, and declares it "discovered" with 100% confidence.

---

## 5. Scope and Mandate for Milestone M5.5

Milestone M5.5 transforms NOMOS from a heuristic hypothesis-ranker into a **self-critical scientific discovery system**:
1. Formulate absolute mathematical model adequacy tests.
2. Implement `nomos/closed_loop/model_adequacy.py` with multi-tier diagnostics.
3. Benchmark against grammar incompleteness (saturating kinetics, $\sin(u)$, non-local terms).
4. Benchmark against missing-state / partial observability (FitzHugh-Nagumo single channel, latent forcing).
5. Deploy a calibrated scientific abstention policy and evaluate risk-coverage Pareto frontiers.
6. Design active falsification experiments that stress-test the leading hypothesis.
7. Implement principled grammar expansion upon model inadequacy detection.
8. Execute a preregistered confirmatory benchmark with frozen thresholds and independent experimental units.
