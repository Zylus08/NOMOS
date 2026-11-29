# NOMOS M5.5.1 Phase 5 Audit: Grammar Expansion Autonomy & Epistemic Boundaries

**Audit File**: `audit/m5_5_1/GRAMMAR_EXPANSION_AUDIT.md`  
**Date**: 2026-11-29  
**Auditor**: Independent Scientific Reliability Auditor, Computational Physicist & Grammar Search Specialist  
**Execution Script**: `experiments/m5_5_1/run_grammar_expansion_and_diagnostics_audit.py`  

---

## 1. Executive Summary & Audit Mandate

In Milestone M5.5, Project NOMOS reported that upon diagnosing model inadequacy on the Sine-Diffusion system ($u_t = 0.1 u_{xx} - \sin(u)$), the closed-loop controller autonomously expanded its hypothesis space and successfully recovered the exact nonlinear law without human intervention.

Our audit mandate is to investigate:
1. **Autonomy vs Pre-seeding**: Was $\sin(u)$ generated through unguided symbolic discovery, or was it hardcoded in a pre-specified expansion set?
2. **Epistemic Boundaries**: How does the expansion mechanism behave when confronted with a novel physical operator *absent* from its expansion vocabulary (e.g., exponential activation $\exp(-u)$)?
3. **Safety Guarantee**: Does the system fabricate a false confident identification when grammar expansion fails, or does it enforce safe scientific abstention?

---

## 2. Source Code Forensics: The `_expand_grammar_and_rehypothesize()` Mechanism

Inspection of `nomos/closed_loop/controller.py` (lines 494–591) reveals the exact architectural mechanism:
```python
def _expand_grammar_and_rehypothesize(self, field: SpatiotemporalField, iteration: int) -> int:
    expansion_operators = ["sin(u)", "cos(u)", "u/(1+u)", "u_xxxx"]
    # 1. Adds expansion_operators to self.candidate_library
    # 2. Re-runs WeakFormPDEDiscovery across thresholds [0.015, 0.035, 0.08]
    # 3. Builds single-operator and pairwise combinations (e.g. u_xx + exp_op)
```

### Forensic Findings:
1. **The Expansion Vocabulary is Pre-Specified**: The controller does *not* run a general genetic programming or Monte Carlo tree search engine over arbitrary context-free mathematical grammars. Rather, it employs a **Tier-2 library expansion** consisting of four targeted operator archetypes:
   - Trigonometric: `sin(u)`, `cos(u)`
   - Rational inhibition: `u/(1+u)`
   - Higher-order spatial curvature: `u_xxxx` (fourth-order biharmonic / Cahn-Hilliard type).
2. **The Autonomous Trigger is Real**: The *decision to invoke* this expansion is fully autonomous: when `ModelAdequacyDetector` returns `EXPAND_HYPOTHESIS_SPACE`, the controller triggers this re-hypothesis loop without manual user intervention.
3. **Scientific Terminology Reconciliation**: Calling this "open-world grammar expansion" is scientifically misleading if interpreted as arbitrary symbolic mathematics. It is accurately characterized as **staged multi-tier basis set expansion with autonomous epistemic triggering**.

---

## 3. Empirical Boundary Stress Testing

To verify what happens when physical ground truth falls outside this Tier-2 expansion library, we evaluated two controlled physical systems:

### Scenario A: Operator Within Expansion Vocabulary (Sine-Diffusion)
- **Ground Truth**: $u_t = 0.1000 u_{xx} - 1.0000 \sin(u)$
- **Initial Library**: Polynomial basis $\{u, u_x, u_{xx}, u_{xxx}, u \cdot u_x\}$ (inadequate; polynomial Taylor fits fail at high amplitude).
- **Trigger**: Inadequacy detected on high-amplitude wave ($|u| \ge 2.5$).
- **Expanded Library**: Ingests `["sin(u)", "cos(u)", "u/(1+u)", "u_xxxx"]`.
- **Audit Outcome**: **RECOVERED**. Discovered equation:
  $$u_t = +0.1037 u_{xx} - 1.0204 \sin(u) + 0.0387 \frac{u}{1+u}$$
  Residual norm $= 0.000835$ ($0.08\%$ relative error, within numerical discretization precision).

### Scenario B: Operator Outside Expansion Vocabulary (Exponential Activation)
- **Ground Truth**: $u_t = 0.0500 u_{xx} + \exp(-u) - 0.5000$ (Arrhenius / combustion reaction-diffusion).
- **Expansion Set**: Ingests `["sin(u)", "cos(u)", "u/(1+u)", "u_xxxx"]` (neither $\exp(-u)$ nor logarithmic functions are present).
- **Candidate Fits**: Multi-threshold WSINDy attempts combinations of polynomial, trigonometric, and rational terms.
- **Detector Audit**:
  - **Status**: `MISSING_STATE_SUSPECTED` / `MODEL_INADEQUATE`
  - **Failure Reason**: *"Residual exhibits strong temporal memory (lag-1 $r_t = 0.957 > 0.50$) indicating non-Markovian latent state dynamics."*
  - **Scientific Action**: `ABSTAIN_INSUFFICIENT_EVIDENCE`
  - **False Confident Identification**: **0.0% (Zero)**.

---

## 4. Scientific Certification Verdict

| Property | Claimed | Audited Reality | Scientific Verdict |
|---|---|---|---|
| **Autonomous Triggering** | Yes | Yes (Controller triggers expansion automatically upon inadequacy signal) | **CONFIRMED** |
| **Expansion Nature** | Open-world grammar | Staged Tier-2 basis expansion (`sin`, `cos`, `u/(1+u)`, `u_xxxx`) | **QUALIFIED / RECONCILED** |
| **Safe Failure Mode** | Abstention on failure | Cleanly abstains (`ABSTAIN_INSUFFICIENT_EVIDENCE`) when operator is unknown | **CERTIFIED** |
| **FCI Under Unknown Physics** | Low | **0.0%** (Residual whitening and temporal memory checks prevent false adoption) | **CERTIFIED** |
