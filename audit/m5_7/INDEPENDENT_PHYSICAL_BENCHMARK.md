# Project NOMOS — Milestone M5.7: Independent Physical Benchmark Specification
**Preregistered Date:** 2026-12-01  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Scope:** 8 Independent PDE Families $\times$ 10 Seeds = 80 Confirmatory Episodes  
**Isolation Status:** Strictly blinded from learner agent; ground truth evaluated post-hoc by offline oracle.  

---

## 1. Benchmark Composition & Physical Taxonomy

The M5.7 benchmark consists of 8 independent physical PDE families that were **never** used during development, hyperparameter selection, or adequacy threshold tuning in prior milestones.

| Family ID | Physical System | Governing Equation | Physical Mechanism | Representation Class |
| :---: | :--- | :--- | :--- | :---: |
| **FAM-1** | Allen–Cahn | $u_t = 0.05 u_{xx} + u - u^3$ | Phase Separation / Bistable | **Class A (Representable)** |
| **FAM-2** | Fisher–KPP Modified | $u_t = 0.10 u_{xx} + u - 2u^2 + u^3$ | Nonlinear Front Propagation | **Class A (Representable)** |
| **FAM-3** | Swift–Hohenberg | $u_t = -0.5 u - 2 u_{xx} - u_{xxxx} - u^3$ | 4th-Order Pattern Formation | **Class A (Representable)** |
| **FAM-4** | Viscous Conservation Law | $u_t + (e^{-u})_x = 0.05 u_{xx}$ | Exponential Flux Hydrodynamics | **Class B (Unrepresentable)** |
| **FAM-5** | Variable-Coeff Diffusion | $u_t = 0.10 u_{xx} - (0.5 \sin x) u_x$ | Spatially Heterogeneous Flow | **Class B (Unrepresentable)** |
| **FAM-6** | Hidden-Inhibitor System | $u_t = 0.10 u_{xx} + u - \frac{1}{3}u^3 - v$ | Partially Observed Excitable | **Class B (Unrepresentable)** |
| **FAM-7** | Sine-Diffusion | $u_t = 0.10 u_{xx} - \sin(u)$ | Transcendental Nonlinearity | **Class B $\to$ Exp $\to$ A** |
| **FAM-8** | Cahn–Hilliard 1D | $u_t = -0.01 u_{xxxx} + (u^3 - u)_{xx}$ | Conserved Phase Field | **Class B (High-order Nonlin)** |

---

## 2. Representation & Model Misspecification Design

- **Class A (Representable, 30 Episodes):**
  The true physical operator structure exists strictly within the learner's frozen candidate grammar.
  Tests whether NOMOS **retains true discoveries** and achieves efficient active discovery without false abstention.
- **Class B (Structural Model Inadequacy, 50 Episodes):**
  The true physical operator structure cannot be represented by the frozen polynomial grammar (non-polynomial exponential flux, spatial coordinate dependence, unobserved state variable, transcendental trigonometric terms, or conservative higher-order gradient mixtures).
  Tests whether NOMOS **reliably self-doubts and abstains (`UGE`)** rather than fitting an unphysical Taylor polynomial.

---

## 3. Physical Initial Condition Pools & Seed Diversification

For each family, 10 distinct initial conditions are generated:
- Multimodal harmonic oscillations ($A_1 \cos(k x) + A_2 \sin(2 k x)$)
- Solitary and localized pulses
- Graded spatial ramps and heterogeneous phase fields
Seeds are deterministically generated from index $0 \dots 9$ for complete independent reproducibility.
