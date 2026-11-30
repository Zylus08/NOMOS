"""
Project NOMOS — Milestone M5.7: Independent Benchmark Physical Systems
Implements 8 physically distinct, un-tuned PDE families:
1. FAM-1: Allen-Cahn (Phase Separation, Representable Class A)
2. FAM-2: Fisher-KPP Modified (Nonlinear Front, Representable Class A)
3. FAM-3: Swift-Hohenberg (Pattern Formation, 4th-Order Dissipative, Representable Class A)
4. FAM-4: Viscous Conservation Law with Exponential Flux (Non-polynomial Hydrodynamics, Unrepresentable Class B)
5. FAM-5: Variable-Coefficient Diffusion (Spatially Inhomogeneous Transport, Unrepresentable Class B)
6. FAM-6: Coupled Hidden-Inhibitor System (Partially Observed Excitable, Unrepresentable Class B)
7. FAM-7: Sine-Diffusion (Transcendental Nonlinearity, Class B -> Exp -> A)
8. FAM-8: Cahn-Hilliard 1D (Conservative 4th-Order Phase Field, Complex Nonlinearity Class B)

All solvers employ high-precision Integrating-Factor Runge-Kutta 4 (IF-RK4) or
conservative fluxes to ensure machine-precision conservation and unconditional linear stability.
"""

from typing import Dict, List, Optional, Tuple, Any, Callable
import numpy as np
from scipy.fft import fft, ifft, fftfreq

from nomos.pde.schema import (
    BoundaryConditionType,
    Grid1D,
    TimeGrid,
    SpatiotemporalField,
)
from nomos.pde.simulators.base import BasePDESimulator


class AllenCahnSimulator(BasePDESimulator):
    """
    1D Allen-Cahn Equation:
        u_t = eps * u_xx + u - u^3
    Governs bistable phase separation with non-conserved order parameter.
    Solved via IF-RK4.
    """
    def __init__(
        self,
        eps: float = 0.05,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="allen_cahn",
            parameters={"eps": float(eps)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.eps = float(eps)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        return self.eps * u_xx + u - u**3

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2

        L_op = -self.eps * k2
        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            k1 = fft(u - u**3)
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * k1)))
            k2_val = fft(u1 - u1**3)
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * k2_val))
            k3 = fft(u2 - u2**3)
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * k3))
            k4 = fft(u3 - u3**3)

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * k1 + 2.0 * E_half * (k2_val + k3) + k4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class FisherKPPModifiedSimulator(BasePDESimulator):
    """
    1D Fisher-KPP with Modified Kinetics:
        u_t = D * u_xx + r * u * (1 - u)^2 = D * u_xx + r*u - 2r*u^2 + r*u^3
    Front propagation with higher-order nonlinear saturation.
    Solved via IF-RK4.
    """
    def __init__(
        self,
        D: float = 0.10,
        r: float = 1.0,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="fisher_kpp_modified",
            parameters={"D": float(D), "r": float(r)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.D = float(D)
        self.r = float(r)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        return self.D * u_xx + self.r * u * (1.0 - u)**2

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2

        L_op = -self.D * k2
        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            def nonlin(curr_u):
                return self.r * curr_u * (1.0 - curr_u)**2

            k1 = fft(nonlin(u))
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * k1)))
            k2_val = fft(nonlin(u1))
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * k2_val))
            k3 = fft(nonlin(u2))
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * k3))
            k4 = fft(nonlin(u3))

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * k1 + 2.0 * E_half * (k2_val + k3) + k4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class SwiftHohenbergSimulator(BasePDESimulator):
    """
    1D Swift-Hohenberg Pattern Formation PDE:
        u_t = (r - 1)*u - 2*u_xx - u_xxxx - u^3
    Solved via IF-RK4.
    """
    def __init__(
        self,
        r: float = 0.5,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="swift_hohenberg",
            parameters={"r": float(r)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.r = float(r)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        u_xxxx = np.real(ifft((k**4) * fft(u)))
        return (self.r - 1.0) * u - 2.0 * u_xx - u_xxxx - u**3

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        L_op = (self.r - 1.0) + 2.0 * (k**2) - (k**4)

        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            n1 = fft(-(u**3))
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * n1)))
            n2 = fft(-(u1**3))
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * n2))
            n3 = fft(-(u2**3))
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * n3))
            n4 = fft(-(u3**3))

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * n1 + 2.0 * E_half * (n2 + n3) + n4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class ViscousConservationLawSimulator(BasePDESimulator):
    """
    1D Viscous Conservation Law with Exponential Flux:
        u_t + (e^{-u})_x = nu * u_xx
        u_t = nu * u_xx + e^{-u} * u_x
    Solved via IF-RK4 with conservative nonlinear advective flux.
    """
    def __init__(
        self,
        nu: float = 0.05,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="viscous_conservation_exponential",
            parameters={"nu": float(nu)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.nu = float(nu)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        flux = np.exp(-u)
        flux_x = np.real(ifft(1j * k * fft(flux)))
        return self.nu * u_xx - flux_x

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        ik = 1j * k
        L_op = -self.nu * (k**2)

        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            def adv_flux(curr_u):
                # -(e^{-u})_x in Fourier space
                return -ik * fft(np.exp(-curr_u))

            k1 = adv_flux(u)
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * k1)))
            k2_val = adv_flux(u1)
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * k2_val))
            k3 = adv_flux(u2)
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * k3))
            k4 = adv_flux(u3)

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * k1 + 2.0 * E_half * (k2_val + k3) + k4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class VariableCoeffDiffusionSimulator(BasePDESimulator):
    """
    1D Inhomogeneous Advection-Diffusion:
        u_t = D * u_xx - (alpha * sin(x)) * u_x
    Solved via IF-RK4 on diffusion operator with Fourier advection.
    """
    def __init__(
        self,
        D: float = 0.10,
        alpha: float = 0.50,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="variable_coeff_diffusion",
            parameters={"D": float(D), "alpha": float(alpha)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.D = float(D)
        self.alpha = float(alpha)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        u_x = np.real(ifft(1j * k * fft(u)))
        return self.D * u_xx - (self.alpha * np.sin(x)) * u_x

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        x = grid.x
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        ik = 1j * k
        c_x = self.alpha * np.sin(x)

        L_op = -self.D * (k**2)
        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            def adv_term(curr_u):
                curr_ux = np.real(ifft(ik * fft(curr_u)))
                return fft(-c_x * curr_ux)

            k1 = adv_term(u)
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * k1)))
            k2_val = adv_term(u1)
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * k2_val))
            k3 = adv_term(u2)
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * k3))
            k4 = adv_term(u3)

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * k1 + 2.0 * E_half * (k2_val + k3) + k4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class HiddenInhibitorSimulator(BasePDESimulator):
    """
    Coupled FitzHugh-Nagumo Reaction-Diffusion with Hidden Inhibitor:
        u_t = Du * u_xx + u - (1/3)*u^3 - v
        v_t = eps * (u + a - b*v)
    The learner observes ONLY u(x, t).
    Solved via coupled IF-RK4.
    """
    def __init__(
        self,
        Du: float = 0.10,
        eps: float = 0.05,
        a: float = 0.70,
        b: float = 0.80,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="hidden_inhibitor_system",
            parameters={"Du": float(Du), "eps": float(eps), "a": float(a), "b": float(b)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.Du = float(Du)
        self.eps = float(eps)
        self.a = float(a)
        self.b = float(b)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        # Apparent right-hand side (unclosed because v is missing)
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        return self.Du * u_xx + u - (u**3)/3.0

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        x = grid.x
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        L_op = -self.Du * (k**2)

        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        v = 0.20 * np.sin(x) # Initial hidden state
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            def nonlin(curr_u, curr_v):
                nu = fft(curr_u - (curr_u**3)/3.0 - curr_v)
                nv = self.eps * (curr_u + self.a - self.b * curr_v)
                return nu, nv

            ku1, kv1 = nonlin(u, v)
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * ku1)))
            v1 = v + 0.5 * dt * kv1

            ku2, kv2 = nonlin(u1, v1)
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * ku2))
            v2 = v + 0.5 * dt * kv2

            ku3, kv3 = nonlin(u2, v2)
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * ku3))
            v3 = v + dt * kv3

            ku4, kv4 = nonlin(u3, v3)
            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * ku1 + 2.0 * E_half * (ku2 + ku3) + ku4)
            u = np.real(ifft(u_next_hat))
            v = v + (dt / 6.0) * (kv1 + 2.0 * kv2 + 2.0 * kv3 + kv4)

            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class SineDiffusionSimulator(BasePDESimulator):
    """
    1D Sine-Diffusion PDE:
        u_t = D * u_xx - beta * sin(u)
    Transcendental nonlinearity. Solved via IF-RK4.
    """
    def __init__(
        self,
        D: float = 0.10,
        beta: float = 1.0,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="sine_diffusion",
            parameters={"D": float(D), "beta": float(beta)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.D = float(D)
        self.beta = float(beta)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        u_xx = np.real(ifft(-(k**2) * fft(u)))
        return self.D * u_xx - self.beta * np.sin(u)

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        L_op = -self.D * (k**2)

        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            n1 = fft(-self.beta * np.sin(u))
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * n1)))
            n2 = fft(-self.beta * np.sin(u1))
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * n2))
            n3 = fft(-self.beta * np.sin(u2))
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * n3))
            n4 = fft(-self.beta * np.sin(u3))

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * n1 + 2.0 * E_half * (n2 + n3) + n4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


class CahnHilliardSimulator(BasePDESimulator):
    """
    1D Cahn-Hilliard Phase Field:
        u_t = -gamma * u_xxxx + (u^3 - u)_xx
    Solved via IF-RK4 on biharmonic term with Fourier conservation.
    """
    def __init__(
        self,
        gamma: float = 0.01,
        domain: Tuple[float, float] = (0.0, 2.0 * np.pi),
        boundary_condition: BoundaryConditionType = BoundaryConditionType.PERIODIC,
    ):
        super().__init__(
            name="cahn_hilliard_1d",
            parameters={"gamma": float(gamma)},
            boundary_condition=boundary_condition,
            domain=domain,
        )
        self.gamma = float(gamma)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def rhs_spatial(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        N = len(u)
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k**2
        u_xxxx = np.real(ifft((k**4) * fft(u)))
        nonlin_xx = np.real(ifft(-k2 * fft(u**3 - u)))
        return -self.gamma * u_xxxx + nonlin_xx

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        N = grid.num_points
        Nt = time_grid.num_steps
        dt = time_grid.dt
        L = grid.domain[1] - grid.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2
        L_op = -self.gamma * (k**4)

        E_half = np.exp(0.5 * dt * L_op)
        E1 = np.exp(dt * L_op)

        u = u0.copy()
        values = np.zeros((Nt, N))
        values[0] = u

        for step in range(1, Nt):
            u_hat = fft(u)
            def nonlin_term(curr_u):
                flux = curr_u**3 - curr_u
                return -k2 * fft(flux)

            n1 = nonlin_term(u)
            u1 = np.real(ifft(E_half * (u_hat + 0.5 * dt * n1)))
            n2 = nonlin_term(u1)
            u2 = np.real(ifft(E_half * u_hat + 0.5 * dt * E_half * n2))
            n3 = nonlin_term(u2)
            u3 = np.real(ifft(E1 * u_hat + dt * E_half * n3))
            n4 = nonlin_term(u3)

            u_next_hat = E1 * u_hat + (dt / 6.0) * (E1 * n1 + 2.0 * E_half * (n2 + n3) + n4)
            u = np.real(ifft(u_next_hat))
            values[step] = u

        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )


# Initial Condition Pool Builders for all 8 families
def build_benchmark_pool(family_name: str, x: np.ndarray, n_candidates: int = 12) -> List[Tuple[str, np.ndarray, float]]:
    """Build diverse physical initial condition pools for closed-loop acquisition."""
    pool = []
    rng = np.random.default_rng(12345)

    if family_name == "Allen-Cahn":
        for i in range(n_candidates):
            amp = 0.5 + 0.4 * (i / n_candidates)
            freq = 1 + (i % 3)
            phase = (i * np.pi) / n_candidates
            u0 = amp * np.cos(freq * x + phase) + 0.1 * np.sin(2 * freq * x)
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Fisher-KPP":
        for i in range(n_candidates):
            base = 0.40 + 0.15 * (i / n_candidates)
            amp = 0.20 + 0.10 * ((i % 4) / 4.0)
            u0 = base + amp * np.cos(x + (i * np.pi) / 6.0)
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Swift-Hohenberg":
        for i in range(n_candidates):
            amp = 0.25 + 0.20 * (i / n_candidates)
            freq = 1 + (i % 2)
            u0 = amp * np.sin(freq * x + (i * np.pi) / 4.0) + 0.05 * np.cos(3 * x)
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Viscous-Conservation":
        for i in range(n_candidates):
            amp = 0.30 + 0.25 * (i / n_candidates)
            freq = 1 + (i % 3)
            u0 = amp * np.sin(freq * x + (i * 0.5))
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Variable-Coeff":
        for i in range(n_candidates):
            amp = 0.50 + 0.35 * (i / n_candidates)
            freq = 1 + (i % 2)
            u0 = amp * np.cos(freq * x + (i * 0.7))
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Hidden-Inhibitor":
        for i in range(n_candidates):
            amp = 0.40 + 0.30 * (i / n_candidates)
            u0 = amp * np.cos(x + (i * np.pi) / 5.0) + 0.15 * np.sin(2 * x)
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Sine-Diffusion":
        for i in range(n_candidates):
            amp = 0.50 + 0.35 * (i / n_candidates)
            freq = 1 + (i % 3)
            u0 = amp * np.sin(freq * x + (i * 0.4))
            pool.append((f"{family_name}_{i}", u0, 1.0))

    elif family_name == "Cahn-Hilliard":
        for i in range(n_candidates):
            amp = 0.40 + 0.30 * (i / n_candidates)
            freq = 1 + (i % 2)
            u0 = amp * np.sin(freq * x + (i * 0.5)) + 0.15 * np.cos(3 * x)
            pool.append((f"{family_name}_{i}", u0, 1.0))

    else:
        for i in range(n_candidates):
            pool.append((f"default_{i}", np.sin(x + i), 1.0))

    return pool
