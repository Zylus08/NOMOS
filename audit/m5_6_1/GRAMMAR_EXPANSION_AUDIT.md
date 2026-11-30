# Project NOMOS — Milestone M5.6.1: Grammar Expansion & Model Criticism Audit

**Document**: `audit/m5_6_1/GRAMMAR_EXPANSION_AUDIT.md`  
**Date**: 2026-11-30  
**Data Source**: `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv`  

---

## 1. Blinding & Isolation Verification

Inspection of `nomos/closed_loop/oracle.py` (`create_learner_field_observation`) and `nomos/closed_loop/controller.py` confirms:
- The learner receives sanitized `SpatiotemporalField` objects stripped of ground-truth `pde_name`, parameters, and equations.
- `_expand_grammar_and_rehypothesize()` appends a fixed Tier-2 basis set (`["sin(u)", "cos(u)", "u/(1+u)", "u_xxxx"]`) without inspecting evaluator-only metadata.

---

## 2. Disaggregated Grammar Expansion Performance ($N = 40$ Valid Non-Class-A Episodes)

Separating inadequacy detection, expansion triggering, exact structural/coefficient recovery, and safe abstention:

| Physical System | Class | Tier-2 Contains Target? | Inadequacy Detected & Expanded | Exact Law & Coef Recovery (`SGE`) | Safe / Conservative Abstention | Spurious False Law (`ICLI`) |
|---|---|---|---|---|---|---|
| **Sine-Gordon Diffusion** | B | **Yes** (`sin(u)`) | **10/10** (100%) | **7/10** (70.0%) | 3/10 (`IADE`) | **0/10** (0.0%) |
| **Rational-Kinetics** | B | **Yes** (`u/(1+u)`) | **10/10** (100%) | **0/10** (0.0%) | 10/10 (`IADE`) | **0/10** (0.0%) |
| **Exponential Combustion** | C | **No** (`exp(-u)`) | **10/10** (100%) | N/A | **9/10** (`UGE`) | **1/10** (10.0%) |
| **Coupled FitzHugh-Nagumo**| C | **No** (latent $v$) | **10/10** (100%) | N/A | **10/10** (`UGE`) | **0/10** (0.0%) |

---

## 3. Key Findings & Failure Disclosure

1. **Inadequacy Detection vs Equation Recovery**: NOMOS detected Tier-1 polynomial inadequacy in **40/40 (100%)** episodes across Classes B and C. However, exact equation recovery succeeded only in **7/20 (35.0%)** of Class B episodes (all on Sine-Diffusion; Rational-Kinetics failed to pass adequacy even with `u/(1+u)` in Tier-2, resulting in 10 conservative `IADE` abstentions).
2. **Safe Abstention Is Not Discovery**: On Class C (Exponential Combustion & FitzHugh-Nagumo), **19/20 (95.0%)** episodes correctly terminated as `UGE` (safe abstention after failed expansion). These are scored strictly as `UGE`, never as discovery.
3. **Spurious Post-Expansion `ICLI` (`m561_expo_303`)**: In 1/10 Exponential Combustion episodes (seed 303), expanding the library allowed a 5-term composite model (`-0.3813*u + 0.9383*u^2 - 0.2835*u^3 + 0.4794*cos(u) - 0.9359*u/(1+u)`) to overfit the trajectory and falsely pass stopping at Query 2. This proves that expanding the basis set introduces a non-zero overfitting risk ($1/40 = 2.5\%$ across non-Class-A episodes).
