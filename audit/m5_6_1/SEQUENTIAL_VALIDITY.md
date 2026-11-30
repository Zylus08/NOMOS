# Project NOMOS — Milestone M5.6.1: Sequential Decision Validity & Per-Query History Audit

**Document**: `audit/m5_6_1/SEQUENTIAL_VALIDITY.md`  
**Date**: 2026-11-30  
**Data Source**: `audit/m5_6_1/AUTHORITATIVE_DECISIONS.csv` (`query_history_json`)  

---

## 1. Critique of Historical M5.6 Claim (`44% -> 0%`)

Milestone M5.6 reported that False Confident Identification decreased monotonically from `44.0%` at Query 1 to `0.0%` at Query 4 (`audit/m5_6/SEQUENTIAL_VALIDITY.csv`).
Forensic inspection reveals two methodological defects in that historical table:
1. **Conflation of Hypothetical Stage Error with Cumulative Episode Error**: In an adaptive closed-loop system with irreversible stopping (`IDENTIFY`), if an episode falsely stops at Query 2, it **remains** a false identification at Queries 3 and 4. Cumulative episode-level error is monotonically **non-decreasing** across queries unless decisions are deferred until budget exhaustion.
2. **Absence of Formal Anytime-Valid Inference**: `ClosedLoopController` and `ModelAdequacyDetector` do **not** implement alpha-spending functions (Pocock / O'Brien-Fleming), sequential probability ratio tests, or anytime-valid e-value martingales.

---

## 2. Reconstructed Per-Query Decision Histories (Real Execution, $N = 40$ Valid Class B+C Episodes)

Reconstructing the exact irreversible per-query histories from `AUTHORITATIVE_DECISIONS.csv` (20 Class B + 20 valid Class C episodes; denominator fixed at $N=40$ with zero silent exclusions):

| Query Horizon | Stopped as `ICLI` (Error) | Stopped as `SGE` / `UGE` / `IADE` | Continuing ($m < M$) | Cumulative Episode `ICLI` Rate ($N=40$) |
|---|---|---|---|---|
| **Query $\le 1$** | 0 | 0 | 40 | **0.0% (0/40)** |
| **Query $\le 2$** | 1 (`m561_expo_303`) | 6 (`SGE` on Sine) | 33 | **2.5% (1/40)** |
| **Query $\le 3$** | 1 | 6 | 33 | **2.5% (1/40)** |
| **Query $\le 4$** | 1 | 39 | 0 | **2.5% (1/40)** |

---

## 3. Qualification of Sequential Guarantees

1. **Empirical Out-of-Sample Holdout Mechanism**: At each query $m \ge 2$, `ModelAdequacyDetector` evaluates weak-form residuals on the newest acquired field (`fields[-1]`). Requiring $\ge 2$ fields for multi-regime parameter stability ($\Delta \theta$) prevents premature Query 1 stopping in 40/40 episodes.
2. **Optional Stopping Vulnerability**: In `m561_expo_303` (Exponential Combustion, seed 303), after Tier-2 grammar expansion added 5 composite terms, the expanded hypothesis passed the stopping gate at Query 2 and terminated early as an irreversible `ICLI`.
3. **Formal Verdict**: NOMOS reduces empirical false discovery relative to BIC-only stopping ($20/40 = 50.0\%$ down to $1/40 = 2.5\%$ on valid Class B+C), but **does NOT possess a formal anytime-valid sequential error guarantee**.
