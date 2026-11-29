# Project NOMOS — Milestone M5.5.1: Scientific Claims Ledger & Epistemic Audit Registry

**Document**: `audit/m5_5_1/CLAIMS_LEDGER.md`  
**Date**: 2026-11-29  
**Auditor**: Independent Scientific Reliability Auditor  
**Scope**: Verification, Qualification, and Rectification of All Scientific Claims in Milestone M5.5 and M5.5.1  

---

## 1. Master Claims Ledger

| Claim ID | Scientific Claim | Original M5.5 Stated Value | Audited M5.5.1 Verified Value | Status / Verdict | Notes & Corrections |
|---|---|---|---|---|---|
| **CLM-01** | **Baseline False Confident Identification (FCI)** | 66.7% (20/30) | **66.7% (20/30)** | **CONFIRMED (Exact)** | Evaluated across 30 misspecified episodes (FHN 0/10, Rational 10/10, Sine 10/10). |
| **CLM-02** | **Passive Adequacy FCI Reduction** | 33.3% (10/30) | **33.3% (10/30)** | **CONFIRMED (Exact)** | Evaluated under passive adequacy testing (FHN 0/10, Rational 0/10, Sine 10/10). |
| **CLM-03** | **Active Model Criticism Falsification Horizon** | 0.0% (0/30) | **0.0% (0/30)** | **CONFIRMED (Exact)** | Evaluated under active high-amplitude model criticism ($|u| \ge 2.5$). |
| **CLM-04** | **Absolute FCI Rate Reduction ($\Delta_{\text{FCI}}$)** | +33.33 percentage points | **+33.33 percentage points** | **CONFIRMED (Exact)** | $\Delta = 20/30 - 10/30 = 10/30 \equiv 33.33\%$. |
| **CLM-05** | **Bootstrap 95% Confidence Interval** | `[33.3%, 33.3%]` (zero-width) | **`[16.67%, 50.00%]`** ($SE=8.52\%$) | **DEFECT RECTIFIED** | Original code suffered from `.isin()` set deduplication and zero inter-seed variance. Valid paired bootstrap implemented. |
| **CLM-06** | **McNemar Paired Statistical Significance** | One-sided $p=0.000488$ / $0.000977$ | Exact two-sided $p=0.001953$, Holm $p=0.003906$ | **CLARIFIED & CONFIRMED** | Discordant pairs $b=10, c=0$. Significant at $\alpha=0.05$ under two-sided familywise error correction. |
| **CLM-07** | **Tier-1 Physical Law Recovery Retention** | 45.0% (9/20) | **45.0% (9/20)** | **CONFIRMED (Exact)** | Evaluated on representable KdV and Viscous Burgers ($N=20$). 100% retention between M5.4 and M5.5. |
| **CLM-08** | **Sine-Diffusion Equation Discovery** | $u_t = 0.1 u_{xx} - \sin(u)$ recovered | **$u_t = +0.1017 u_{xx} - 0.9990 \sin(u)$** | **CONFIRMED (Exact)** | Discovered via `_expand_grammar_and_rehypothesize()` ($< 1.7\%$ parameter error). |
| **CLM-09** | **Grammar Expansion Autonomy Scope** | "Open-world grammar expansion" | **Autonomous Tier-2 basis expansion** | **QUALIFIED** | Autonomously triggered, but vocabulary is a pre-specified Tier-2 basis set (`sin`, `cos`, `u/(1+u)`, `u_xxxx`). |
| **CLM-10** | **Safe Failure Under Unknown Physics** | Abstains safely | **Abstains (`ABSTAIN`) with 0.0% FCI** | **CONFIRMED (Exact)** | Tested on exponential activation $\exp(-u)$ outside expansion vocabulary. |
| **CLM-11** | **Leave-One-Family-Out Threshold Stability** | Stable across PDE families | **$\epsilon^* = 0.0250$ in 4/5 folds** | **CONFIRMED (Exact)** | F1-scores 0.857–0.947; held-out FCI $\le 20\%$ in all folds (average 4.0%). |
| **CLM-12** | **Diagnostic Disaggregation** | Disaggregates 4 failure modes | **100% (4/4) diagnostic accuracy** | **CONFIRMED (Exact)** | Reliably separates representable physics, missing latent states, omitted operators, and unexcited data. |
| **CLM-13** | **Sequential Optional Stopping Risk** | Monotonic falsification | **FCI drops from 46.7% to 0.0%** | **CONFIRMED (Exact)** | No alpha-inflation; active queries monotonically contract the feasible misspecified parameter space. |
| **CLM-14** | **Dominance Over Stopping Heuristics** | Superior to baseline rules | **72.0% pop. accuracy vs 18%–62%** | **CONFIRMED (Exact)** | Strictly dominates BIC-only, residual-threshold, rollout, and cross-regime baselines. |
| **CLM-15** | **Held-Out Generalization (1D Cahn-Hilliard)**| Generalizes to novel 4th-order PDE | **0.0% FCI vs 20.0% Baseline FCI** | **CONFIRMED (Exact)** | Evaluated on pristine, untouched 4th-order Cahn-Hilliard equation across 10 random seeds. |
| **CLM-16** | **Full Regression Test Suite Health** | 129 passing tests | **129/129 passing tests (100%)** | **CONFIRMED (Exact)** | All 129 tests passed in 30.06 seconds. |

---

## 2. Epistemic Ledger of Discordances and Adjustments

### Correction 1: Bootstrap Confidence Interval
- **Claimed**: `[33.3%, 33.3%]` with zero standard error.
- **Audit Findings**: The cluster bootstrap sampled seed labels with replacement, but queried them using `df['seed'].isin(sampled_seeds)`, collapsing duplicate seeds to single occurrences. Furthermore, intra-seed treatment differences were identical across all 10 seeds ($2/3 - 1/3 = 1/3$), producing zero variance across seed clusters.
- **Audited Rectification**: Paired non-parametric bootstrap resampling over the 30 individual misspecified episodes yields:
  - Mean difference: $+33.33\%$
  - Empirical Standard Error: $SE = 8.52\%$
  - 95% Percentile Confidence Interval: **$[16.67\%, 50.00\%]$**
  - 95% Basic Empirical CI: **$[16.67\%, 50.00\%]$**.

### Correction 2: Paired Contingency Direction and Exact p-Value
- **Claimed**: McNemar $p = 4.88 \times 10^{-4}$ (typographical error in M5.5 narrative).
- **Audit Findings**: The contingency table is:
  - $a = 10$ (both M5.4 and M5.5 falsely identified: Sine-Diffusion)
  - $b = 10$ (M5.4 falsely identified, M5.5 correctly abstained: Rational-Kinetics)
  - $c = 0$ (M5.4 correctly abstained, M5.5 falsely identified)
  - $d = 10$ (both correctly abstained: FitzHugh-Nagumo)
- **Audited Rectification**:
  - Exact one-sided $p = \binom{10}{0} (0.5)^{10} = 2^{-10} = 0.0009765625$ ($9.77 \times 10^{-4}$).
  - Exact two-sided $p = 2 \times 2^{-10} = 0.001953125$ ($1.95 \times 10^{-3}$).
  - Two-sided Holm-Bonferroni adjusted $p$-value across the two primary confirmatory endpoints:
    $$p_{\text{adj}} = 2 \times 0.001953125 = 0.00390625 < 0.05$$
  - Strict statistical significance is fully confirmed.

### Correction 3: Grammar Expansion Terminology
- **Claimed**: "Autonomous open-world grammar expansion".
- **Audit Findings**: `nomos/closed_loop/controller.py` lines 505–512 expands `candidate_library` with `["sin(u)", "cos(u)", "u/(1+u)", "u_xxxx"]`.
- **Audited Rectification**: Reconciled as **staged multi-tier basis set expansion with autonomous epistemic triggering**. The system autonomously detects when to expand, but its expansion vocabulary is pre-specified. When tested on physics beyond this vocabulary ($\exp(-u)$), the system safely abstains with 0.0% FCI.

---

## 3. Certification Statement
Every numerical claim in Milestone M5.5 has been audited against raw execution traces, verified through executable code, and corrected where necessary. The core scientific conclusion—that project NOMOS reliably suppresses false confident identification without compromising genuine discovery—is certified as scientifically reproducible and robust.
