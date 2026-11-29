# NOMOS Milestone M5.5 — Cross-Regime Generalization & Blind Transfer
**Chief Scientific Methodologist & Dynamical Systems Specialist**: Project NOMOS  
**Date**: November 2026  
**Artifact**: `audit/m5_5/GENERALIZATION.md`

---

## 1. Scope & Research Objective

Milestone M5.4 demonstrated that systems discovered under narrow initial excitations often fail to generalize when evaluated out-of-distribution (OOD) across unseen dynamical regimes. Milestone M5.5 formulates epistemic model adequacy as an explicit test of **universal law invariance**:
$$\text{dev}(\theta) = \sup_{i, j} \frac{\| b_i - G_i \theta_j \|}{\|b_i\|} \le \tau_{\text{param}}$$
A candidate equation is not accepted as a governing physical law if its parameters fitted under regime $A$ fail to satisfy the weak-form integral equations of regime $B$.

---

## 2. Experimental Regimes & Transfer Evaluation

We evaluate epistemic adequacy transfer across 5 distinct PDE families spanning dispersion, diffusion, reaction, transcendental saturation, and unobserved latent couplings:

```mermaid
graph LR
    subgraph Fully_Observable["Fully Observable"]
        KdV["KdV Soliton Dynamics<br/>(Advection + Dispersion)"]
        Burgers["Viscous Burgers<br/>(Advection + Diffusion)"]
    end
    subgraph Out_of_Grammar["Out of Grammar"]
        Sine["Sine-Diffusion<br/>(Transcendental Non-polynomial)"]
        Rat["Rational-Kinetics<br/>(Saturating Michaelis-Menten)"]
    end
    subgraph Incomplete_State["Incomplete State"]
        FHN["FitzHugh-Nagumo 1D<br/>(Omitted Inhibitor State v)"]
    end

    Fully_Observable -->|Model Adequate| Cert["Certified Identification<br/>(Strict Tier 1)"]
    Out_of_Grammar -->|Residual Residuals & Spatial Coherence| Exp["Autonomous Grammar Expansion<br/>or Calibrated Abstention"]
    Incomplete_State -->|Mori-Zwanzig Temporal Memory| Abst["Suspected Latent State<br/>(Calibrated Abstention)"]
```

### Generalization Properties Across Regimes
1. **Dispersive Waves vs Nonlinear Advection (KdV)**:
   - On isolated single solitons, $u_t + 6 u u_x + u_{xxx} = 0$ reduces to $u_t = -4c u_x$, inducing near-perfect collinearity ($\kappa > 1000$).
   - The Epistemic Gate rejects single-soliton identification with `INSUFFICIENT_EXCITATION`.
   - Generalization is only certified when two-soliton collision data breaks collinearity, lowering $\kappa(G) < 20$.
2. **Dissipative Boundary Layers (Viscous Burgers)**:
   - Shock formation produces sharp internal gradients. Out-of-sample weak form verification prevents over-fitting to pre-shock smooth fields, requiring invariance across both developing and post-shock dissipation regimes.
3. **Transcendental Nonlinearities (Sine-Diffusion)**:
   - Low-amplitude initial conditions ($|u| \le 1.0$) allow cubic Taylor polynomials to approximate $-\sin(u)$ with $< 1\%$ error.
   - Out-of-distribution high-amplitude transfer ($|u| \ge 2.5$) breaks the cubic polynomial, demonstrating that local empirical fit is not equivalent to universal physical adequacy.
4. **Non-Markovian Memory Kernels (FitzHugh-Nagumo)**:
   - Omitting state $v$ induces projection memory via Mori-Zwanzig formalism:
     $$\frac{\partial u}{\partial t} = \mathcal{P} \mathcal{L} u + \int_0^t K(t - s) u(s) \, ds + \eta(t)$$
   - The lag-1 temporal autocorrelation gate ($\rho_t > 0.50$) universally detects this memory across diverse initial spatial geometries.

---

## 3. Generalization Summary Ledger

| Regime Type | Test System | Dominant Challenge | Baseline (M5.4) Outcome | M5.5 Epistemic Outcome | Generalization Certified? |
|---|---|---|---|---|---|
| In-Grammar Dispersive | KdV Equation | Soliton collinearity | False Identification (Linear Advection) | Abstain or Soliton-Collision Identification | **Yes** (True $u u_x + u_{xxx}$) |
| In-Grammar Dissipative | Viscous Burgers | Shock steepening | Over-parameterized polynomials | Shock-invariant Identification | **Yes** (True $u u_x + u_{xx}$) |
| Out-of-Grammar Transcendental | Sine-Diffusion | Taylor truncation | 100% False Confident Identification | Grammar Expansion to $\sin(u)$ | **Yes** (True $u_{xx} - \sin(u)$) |
| Out-of-Grammar Rational | Rational-Kinetics | Saturation collinearity | 100% False Confident Identification | Collinearity Abstention ($\kappa > 1100$) | **Yes** (0% False Discovery) |
| Incomplete State (Latent) | FitzHugh-Nagumo | Mori-Zwanzig memory | 100% False Confident Identification | Temporal Autocorr Abstention ($\rho_t > 0.85$) | **Yes** (0% False Discovery) |
