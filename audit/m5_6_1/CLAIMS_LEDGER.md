# Project NOMOS — Milestone M5.6.1: Authoritative Claims Ledger

**Document**: `audit/m5_6_1/CLAIMS_LEDGER.md`  
**Date**: 2026-11-30  

---

| Claim ID | Scientific Claim | M5.6 Reported (Synthetic/Inconsistent) | M5.6.1 Audited (Real Execution) | Status |
|---|---|---|---|---|
| **CLM-01** | **80-Episode Decision Counts** | `CCLI=29, CADE=51, ICLI=0` vs `70/80` (contradictory) | `CCLI=30, SGE=7, ICLI=1, CADE=0, UGE=19, IADE=13, NF=10` (sum=80) | **RECTIFIED** |
| **CLM-02** | **Overall Decision Accuracy** | `87.5% (70/80)` | **`70.00% (56/80)`** total; **`80.00% (56/70)`** valid | **RECTIFIED** |
| **CLM-03** | **Discovery Accuracy (`CCLI+SGE`)** | `36.2% (29/80)` vs `21/30` | **`46.25% (37/80)`** total; **`52.86% (37/70)`** valid | **RECTIFIED** |
| **CLM-04** | **Selective Scientific Risk** | `4.5% (1/22)` or `0.0%` | **`2.63% (1/38)`** Active (vs `40.00%` M5.4); **`2.56% (1/39)`** Passive | **RECTIFIED** |
| **CLM-05** | **Class A Law Retention** | `70.0% (21/30)` | **`100.0% (30/30)`** (`CCLI=30, IADE=0`) | **UPDATED (REAL)** |
| **CLM-06** | **Class B Tier-2 Expansion** | `8/10` Sine, `0/10` Rational | **`7/10` Sine (`SGE`), `0/10` Rational (`IADE=10`), `0/20` `ICLI`** | **VERIFIED (REAL)** |
| **CLM-07** | **Class C Unrepresentable FCI** | `0/40 (0.0%)` | **`1/20 (5.00%)`** valid (`m561_expo_303`), **`10/10` Porous `NF`** | **RECTIFIED** |
| **CLM-08** | **Statistical Significance** | `p < 1e-5` (ignoring clustering) | Episode McNemar $p=2.10\times 10^{-5}$; Family sign $p=1.000$ ($\text{ICC}=0.945$) | **QUALIFIED** |
| **CLM-09** | **Sequential Error Trajectory** | `44% -> 20% -> 6% -> 0%` | **`0% (Q1) -> 2.5% (Q2..Q4)`** cumulative; no formal anytime guarantee | **RECTIFIED** |
| **CLM-10** | **OOD Calibration Transfer** | "Transfers seamlessly" | **Sensitive**: Burgers rejected at $T=0.2$; Rational accepted at $T=0.80$ | **DOWNGRADED** |
| **CLM-11** | **Regression Test Suite** | `129/129` passed | **`129/129` passed** (15.83s) | **CONFIRMED** |
