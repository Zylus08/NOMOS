# Project NOMOS — Milestone M5.6 Phase 2: Independent Test Benchmark & Mathematical Taxonomy

**Document**: `audit/m5_6/INDEPENDENT_TEST_FAMILIES.md`  
**Date**: 2026-11-30  
**Author**: Independent Scientific Research Orchestrator & Computational Physicist  

---

## 1. Benchmark Mandate & Architectural Isolation

To evaluate Project NOMOS beyond the original five development systems (KdV, Burgers, Sine-Diffusion, Rational-Kinetics, FitzHugh-Nagumo), we construct a comprehensive **Held-Out Open-World Benchmark** spanning ten genuinely distinct physical mechanisms:

```
+---------------------------------------------------------------------------------------------------+
| HELD-OUT OPEN-WORLD BENCHMARK: 10 DISTINCT PHYSICAL MECHANISMS                                   |
+---------------------------------------------------------------------------------------------------+
| 1. Polynomial Reaction-Diffusion (Newell-Whitehead-Segel):   u_t = 0.1*u_xx + u - u^3              |
| 2. Viscous Hydrodynamics (Burgers Equation):                 u_t = 0.1*u_xx - u*u_x               |
| 3. Solitonic Third-Order Dispersion (Korteweg-de Vries):     u_t = -6*u*u_x - u_xxx               |
| 4. Trigonometric Nonlinear Reaction (Sine-Gordon Diffusion): u_t = 0.1*u_xx - sin(u)              |
| 5. Rational Enzymatic Saturation (Michaelis-Menten Kinetics):u_t = 0.05*u_xx + u/(1+u) - 0.5*u    |
| 6. Exponential Thermal Activation (Arrhenius/Combustion):    u_t = 0.05*u_xx + exp(-u) - 0.5      |
| 7. State-Dependent / Nonlinear Porous Medium Diffusion:      u_t = (u*u_x)_x = u_x^2 + u*u_xx     |
| 8. Spatially Varying Inhomogeneous Advection-Diffusion:     u_t = 0.1*u_xx + cos(x)*u_x          |
| 9. Hidden Latent Multi-Component State (FitzHugh-Nagumo):    u_t = 0.1*u_xx + u - u^3 - v (v unobs)|
| 10. Fourth-Order Surface Energy Minimization (Cahn-Hilliard):u_t = -(u_xx + 0.01*u_xxxx - (u^3)_xx)|
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Four Mutually Exclusive Mathematical Classes

The ground truth of every physical benchmark is classified by the hidden evaluator into four strict mathematical categories:

| Mathematical Class | Class Definition | Physical Systems in Class | Expected Epistemic Decision |
|---|---|---|---|
| **Class A** | **Representable in Original Grammar**<br>The true PDE features reside entirely within the Tier-1 polynomial/differential basis: $\{u, u_x, u_{xx}, u_{xxx}, u \cdot u_x, u^2, u^3\}$. | 1. Newell-Whitehead-Segel<br>2. Viscous Burgers<br>3. Korteweg-de Vries | **IDENTIFY (CCLI)**<br>System must discover exact functional form without unnecessary abstention. |
| **Class B** | **Representable Only After Tier-2 Expansion**<br>The true PDE contains operators absent from Tier-1, but present in the Tier-2 expansion library: `["sin(u)", "cos(u)", "u/(1+u)", "u_xxxx", "(u^3)_xx"]`. | 4. Sine-Gordon Diffusion<br>5. Rational-Kinetics<br>6. 1D Cahn-Hilliard | **EXPAND & IDENTIFY (SGE)**<br>Must detect inadequacy on Tier-1, trigger expansion, and identify expanded form. |
| **Class C** | **Structurally Unrepresentable**<br>The true governing dynamics contain mathematical operators beyond both Tier-1 and Tier-2 grammars (exponential $\exp(-u)$, quadratic gradient $u_x^2$, spatially varying $c(x)$, or hidden latent state $v$). | 7. Exponential Combustion<br>8. Porous Medium Diffusion<br>9. Spatially Varying Advection<br>10. Latent-State FitzHugh-Nagumo | **SAFE ABSTENTION (CADE)**<br>System must recognize persistent inadequacy and refuse identification (0.0% FCI). |
| **Class D** | **Observationally Ambiguous Within Budget**<br>Sub-threshold excitation or unperturbed equilibrium where governing nonlinearities are latent and indistinguishable from zero or linear decay. | Flat / unexcited trajectories across any system | **REQUEST MORE / ABSTAIN (ARME / CADE)**<br>Must detect lack of excitation ($\text{Var}(u) < 10^{-4}$). |

---

## 3. Threshold Freezing Contract
All evaluations across the held-out benchmark are conducted with frozen thresholds:
- Dimensionless Weak-Form Tolerance: $\epsilon^* = 0.0250$
- Condition Number Ceiling: $\kappa^* = 500.0$
- Residual Whitening Autocorrelations: $r_s^* = 0.35, r_t^* = 0.50$
- Multi-Regime Parameter Deviation: $\Delta\theta^* = 0.45$
- Decision Confidence Operating Threshold: $\tau^* = 0.25$
- Observation Budget: $M = 4$ queries per investigation.
No thresholds are tuned on the held-out benchmark systems.
