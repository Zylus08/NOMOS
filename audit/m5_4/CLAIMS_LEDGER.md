# PROJECT NOMOS — MILESTONE M5.4 SCIENTIFIC CLAIMS LEDGER

**Date:** 2026-11-28  
**Auditor:** Chief Research Scientist & Independent Falsification Auditor  
**Status:** **FROZEN AT MILESTONE INCEPTION**  

---

### Historical Claims Under Adversarial Review

| Claim ID | Historical Claim in Literature / M5.3.1 | Historical Reported Metric | Specific Falsification Test in M5.4 | Audit Status |
|:---:|:---|:---|:---|:---:|
| **CLM-01** | Active learning provides $+16\%$ gain over fixed schedules across all physical dynamics. | $+16.00\%$ overall ($p = 1.45 \times 10^{-4}$) | Test whether gain survives when candidate pool ordering is randomized or replaced by a strong space-filling schedule. | **UNDER ABLATION** |
| **CLM-02** | The active advantage is uniform across 1D and 2D PDE systems. | Implied uniform superiority in Figure 2/3 | Measure per-system stratified differences; test whether 2D reaction-diffusion gains are statistically zero. | **FALSIFIED IN REPRODUCTION** (2D gain is 0.0%) |
| **CLM-03** | Active learning is statistically non-superior to random acquisition because random has 87% chance of picking an informative state. | Random achieves 39% vs Active 45% ($p = 0.146$) | Test whether 87% was a system-specific artifact of Burgers ($K=4$), and evaluate active vs. random as candidate pool size scales to $K=8, 16, 32$. | **UNDER TEST** |
| **CLM-04** | Instantaneous vector-field divergence $\mathcal{D}(u_0)$ at $t=0$ accurately approximates multi-step trajectory divergence. | $\|u_1(t) - u_2(t)\|^2 \approx t^2 \mathcal{D}(u_0)$ | Compare instantaneous divergence with finite-horizon model rollouts across stiff, dissipative, and high-frequency initial conditions. | **UNDER VERIFICATION** |
| **CLM-05** | NOMOS achieves closed-loop physical law discovery on genuinely new physical equations. | Brusselator and Cahn-Hilliard in M5.1 | Test on genuinely new PDE families (e.g. Schnakenberg reaction-diffusion, nonlinear cross-diffusion) with evaluator-only ground truth. | **UNDER TEST** |
| **CLM-06** | The controller avoids false discoveries under severe noise and model misspecification. | False identification rate 29% | Subject controller to missing sensor masks, correlated noise, and structurally misspecified operator grammars. | **UNDER STRESS TEST** |
