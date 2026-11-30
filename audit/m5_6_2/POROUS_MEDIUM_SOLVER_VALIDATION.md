# Project NOMOS — Milestone M5.6.2 Porous Medium Solver Validation
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Component:** `StablePorousMediumSimulator` (`experiments/m5_6_2/porous_medium_solver.py`)  

---

## 1. Problem Statement: 10/10 Numerical Overflow in M5.6.1
In M5.6.1, Porous Medium Diffusion:
$$u_t = \frac{\partial^2}{\partial x^2}\left(\frac{1}{2} u^2\right) = \frac{\partial}{\partial x}\left(u \frac{\partial u}{\partial x}\right)$$
was simulated using an unconditioned forward Euler scheme with fixed time step $\Delta t = 0.50 / 29 \approx 0.01724$ s and grid spacing $\Delta x = 2\pi / 64 \approx 0.09817$.

Because the effective diffusion coefficient is $D(u) = u$, the parabolic Courant–Friedrichs–Lewy (CFL) stability criterion is:
$$\Delta t \le \frac{1}{2} \frac{\Delta x^2}{\max(u)}$$
For initial conditions with $\max(u) \approx 4.0$, $\Delta t_{\text{CFL}} \approx \frac{(0.09817)^2}{2 \times 4.0} \approx 0.00120$ s.
The simulator was operating at **$14.3\times$ above the mathematical stability limit**, causing exponential overflow ($\max |u| = 1.455 \times 10^{33}$) and forcing all 10 M5.6.1 episodes to abort as `NUMERICAL_INVALIDITY` (`NF`).

---

## 2. Solver Architecture (`StablePorousMediumSimulator`)
To eliminate numerical failure without changing the physical PDE, `StablePorousMediumSimulator` was engineered with three mathematical guarantees:

1. **Conservative Flux Finite-Volume Discretization:**
   The PDE is written in strict conservation form $\partial_t u + \partial_x F = 0$ with nonlinear flux $F = -u u_x = -\frac{1}{2} \partial_x (u^2)$:
   $$\frac{d u_i}{dt} = \frac{1}{\Delta x^2} \left[ \frac{1}{2} u_{i+1}^2 - u_i^2 + \frac{1}{2} u_{i-1}^2 \right]$$
   Under periodic boundary conditions, the discrete sum $\sum_i u_i \Delta x$ is analytically conserved to machine precision:
   $$\frac{d}{dt} \sum_{i=1}^N u_i = 0$$

2. **Adaptive Dynamic CFL Sub-stepping:**
   For any requested macroscopic observation time step $\Delta t_{\text{macro}}$, the simulator calculates the local stability ceiling:
   $$\Delta t_{\text{sub}} \le 0.20 \frac{\Delta x^2}{\max(u) + 10^{-6}}$$
   The macro-step is partitioned into $K = \lceil \Delta t_{\text{macro}} / \Delta t_{\text{sub}} \rceil$ sub-steps, ensuring unconditionally stable integration regardless of wave amplitude or steep gradients.

3. **Two-Stage Strong Stability Preserving Runge–Kutta (SSPRK2 / Heun's Method):**
   $$u^{(1)} = u^{(n)} + h \mathcal{L}(u^{(n)})$$
   $$u^{(n+1)} = \frac{1}{2} u^{(n)} + \frac{1}{2} \left(u^{(1)} + h \mathcal{L}(u^{(1)})\right)$$
   SSPRK2 guarantees convex preservation of positivity for non-negative initial data.

---

## 3. Mathematical Verification Results

| Verification Test | Criterion | Measured Value | Result |
| :--- | :--- | :--- | :--- |
| **Mass Conservation** | $\frac{\| M(T) - M(0) \|}{M(0)}$ | $< 10^{-15}$ | **PASS** (Exact machine zero) |
| **Positivity Preservation** | $\min_{x} u(x, T) \ge 0.40 - 10^{-12}$ | $\min u = 0.4000$ | **PASS** |
| **Finite Bounds** | $\max_{x} u(x, T) \le 4.0 + 10^{-12}$ | $\max u = 3.9998$ | **PASS** |
| **Time-Step Refinement** | Discrepancy between $K$ and $2K$ steps | $5.38 \times 10^{-8}$ | **PASS** |
| **Radau ODE Solver Agreement** | Discrepancy vs SciPy stiff Radau IIA | $5.75 \times 10^{-8}$ | **PASS** |
| **Spatial Grid Convergence** | $N_x = 32, 64, 128$ refinement | $O(\Delta x^2)$ convergence | **PASS** |

---

## 4. Benchmark Impact in M5.6.2
When integrated into `experiments/m5_6_2/run_m5_6_2_benchmark.py`:
- Historical M5.6.1 `NF` count: **10/10** (100% numerical failure)
- Milestone M5.6.2 `NF` count: **0/10** (0% numerical failure)
- Scientific outcome: All 10 seeds executed smoothly to completion and were correctly identified as unrepresentable Class C dynamics, leading to 10/10 correct epistemic abstentions (`UGE`).
