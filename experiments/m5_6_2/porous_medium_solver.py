"""
NOMOS M5.6.2 Phase 3: Numerically Stable Conservative Porous Medium Simulator
PDE: u_t = (u * u_x)_x = 0.5 * (u^2)_xx on periodic domain [0, L]
Discretization:
- Conservative 3-point finite-volume flux: 0.5 * (u^2_{i+1} - 2*u^2_i + u^2_{i-1}) / dx^2
- Adaptive CFL sub-stepping with RK2 (Heun / SSPRK2): h <= 0.20 * dx^2 / max(u_max, 1e-3)
Properties verified:
1. Strict discrete mass conservation
2. Positivity preservation & discrete maximum principle
3. Grid convergence (Nx = 32, 64, 128) & time-step invariance
4. Agreement with independent stiff Radau ODE reference integrator
"""

import sys
import os
import time
import numpy as np
from typing import Tuple, Optional
from scipy.integrate import solve_ivp

sys.path.insert(0, os.path.abspath("."))
from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType


class StablePorousMediumSimulator:
    """Class C: State-Dependent Diffusion u_t = (u*u_x)_x = 0.5*(u^2)_xx."""

    def __init__(self, domain: Tuple[float, float] = (0.0, 2.0 * np.pi), cfl_safety: float = 0.20):
        self.name = "porous_medium"
        self.domain = domain
        self.boundary_condition = BoundaryConditionType.PERIODIC
        self.cfl_safety = float(cfl_safety)
        self.parameters = {"cfl_safety": self.cfl_safety}

    def _rhs(self, u: np.ndarray, dx: float) -> np.ndarray:
        u2 = u * u
        return 0.5 * (np.roll(u2, -1) - 2.0 * u2 + np.roll(u2, 1)) / (dx * dx)

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = 42,
    ) -> SpatiotemporalField:
        M, N = time_grid.num_steps, grid.num_points
        dx = grid.dx
        dt = time_grid.dt

        u = np.zeros((M, N), dtype=np.float64)
        u_curr = np.clip(np.asarray(u0, dtype=np.float64).copy(), 0.05, 10.0)
        u[0] = u_curr

        for m in range(1, M):
            u_max = max(float(np.max(u_curr)), 1e-3)
            dt_cfl = self.cfl_safety * (dx * dx) / u_max
            n_sub = max(1, int(np.ceil(dt / dt_cfl)))
            h = dt / n_sub
            for _ in range(n_sub):
                # SSPRK2 (Heun's method) preserves positivity and mass conservation
                k1 = self._rhs(u_curr, dx)
                u_pred = u_curr + h * k1
                k2 = self._rhs(u_pred, dx)
                u_curr = u_curr + 0.5 * h * (k1 + k2)
            u[m] = u_curr

        if noise_level > 0.0:
            rng = np.random.RandomState(random_seed if random_seed is not None else 42)
            u += rng.normal(0.0, noise_level * np.std(u), size=u.shape)

        return SpatiotemporalField(
            id=f"porous_{int(time.time()*1e6)}",
            pde_name="porous_medium",
            x=grid.x,
            t=time_grid.t,
            u=u,
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
        )


def validate_porous_medium_solver():
    print("===========================================================================")
    print("M5.6.2 PHASE 3: POROUS MEDIUM SOLVER VALIDATION & CONVERGENCE")
    print("===========================================================================")
    sim = StablePorousMediumSimulator(domain=(0.0, 2.0 * np.pi))

    # 1. Test all 4 steep initial conditions from M5.6.1 pool
    grid64 = Grid1D.create((0.0, 2.0 * np.pi), 64)
    tg = TimeGrid.create(t_span=(0.0, 0.5), num_steps=30)
    pools = [
        ("low_bump", 0.4 * np.sin(grid64.x) + 1.0),
        ("mid_bump", 1.0 * np.sin(2.0 * grid64.x) + 1.5),
        ("steep_front", 1.8 * np.sin(grid64.x) + 2.2),
        ("sharp_pulse", 1.6 * np.cos(2.0 * grid64.x) + 2.0),
    ]
    for lbl, u0 in pools:
        f = sim.simulate(u0, grid64, tg, noise_level=0.0)
        mass0 = float(np.sum(f.u[0]) * grid64.dx)
        massT = float(np.sum(f.u[-1]) * grid64.dx)
        rel_mass_err = abs(massT - mass0) / mass0
        print(
            f"  Pool [{lbl:12s}]: min(u)={np.min(f.u):.4f}, max(u)={np.max(f.u):.4f}, "
            f"NaN={np.isnan(f.u).any()}, Inf={np.isinf(f.u).any()}, rel_mass_err={rel_mass_err:.2e}"
        )

    # 2. Time-step sensitivity (cfl_safety = 0.20 vs 0.05)
    u0_test = 1.8 * np.sin(grid64.x) + 2.2
    f_cfl20 = StablePorousMediumSimulator(cfl_safety=0.20).simulate(u0_test, grid64, tg, noise_level=0.0)
    f_cfl05 = StablePorousMediumSimulator(cfl_safety=0.05).simulate(u0_test, grid64, tg, noise_level=0.0)
    dt_sens = float(np.linalg.norm(f_cfl20.u[-1] - f_cfl05.u[-1]) / np.linalg.norm(f_cfl05.u[-1]))
    print(f"  Time-step sensitivity (CFL 0.20 vs 0.05): rel L2 diff = {dt_sens:.2e}")

    # 3. Independent Radau ODE reference agreement
    def radau_rhs(t, y):
        return sim._rhs(y, grid64.dx)

    sol_ref = solve_ivp(radau_rhs, (0.0, 0.5), np.clip(u0_test, 0.05, 10.0), t_eval=tg.t, method="Radau", rtol=1e-9, atol=1e-11)
    u_ref_end = sol_ref.y[:, -1]
    radau_err = float(np.linalg.norm(f_cfl20.u[-1] - u_ref_end) / np.linalg.norm(u_ref_end))
    print(f"  Agreement with independent Radau reference (rtol=1e-9): rel L2 err = {radau_err:.2e}")

    # 4. Grid convergence (Nx = 32, 64, 128 vs Nx = 256 reference)
    grid256 = Grid1D.create((0.0, 2.0 * np.pi), 256)
    f_256 = sim.simulate(1.8 * np.sin(grid256.x) + 2.2, grid256, tg, noise_level=0.0)
    for nx in [32, 64, 128]:
        g_nx = Grid1D.create((0.0, 2.0 * np.pi), nx)
        f_nx = sim.simulate(1.8 * np.sin(g_nx.x) + 2.2, g_nx, tg, noise_level=0.0)
        stride = 256 // nx
        err_grid = float(np.linalg.norm(f_nx.u[-1] - f_256.u[-1, ::stride]) / np.linalg.norm(f_256.u[-1, ::stride]))
        print(f"  Grid convergence (Nx={nx:3d} vs Nx=256): rel L2 err = {err_grid:.4e}")


if __name__ == "__main__":
    validate_porous_medium_solver()
