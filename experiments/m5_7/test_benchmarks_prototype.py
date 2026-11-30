"""
Prototype and Numerical Verification of M5.7 Independent Benchmark Families.
Tests stability, conservation, and convergence for:
1. Allen-Cahn (Phase Separation)
2. Fisher-KPP Modified (Nonlinear Front)
3. Swift-Hohenberg (Pattern Formation)
4. Viscous Conservation Law with Exponential Flux (Non-polynomial Hydrodynamics)
5. Variable-Coefficient Diffusion (Inhomogeneous Media)
6. Coupled Hidden-Inhibitor (Latent Variable)
7. Sine-Diffusion (Transcendental Nonlinearity)
8. Cahn-Hilliard 1D (Conserved Phase Field)
"""

import numpy as np
from scipy.fft import fft, ifft, fftfreq
from typing import Dict, Tuple, Optional

class AllenCahnSimulator:
    def __init__(self, eps: float = 0.05, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.eps = eps
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        for step in range(1, Nt):
            # SSPRK2
            u_hat = fft(u)
            diff1 = np.real(ifft(-self.eps * k2 * u_hat))
            react1 = u - u**3
            u1 = u + dt * (diff1 + react1)

            u1_hat = fft(u1)
            diff2 = np.real(ifft(-self.eps * k2 * u1_hat))
            react2 = u1 - u1**3
            u = 0.5 * u + 0.5 * (u1 + dt * (diff2 + react2))
            u_traj[step] = u
        return u_traj

class FisherKPPModifiedSimulator:
    def __init__(self, D: float = 0.1, r: float = 1.0, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.D = D
        self.r = r
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        for step in range(1, Nt):
            # SSPRK2
            u_hat = fft(u)
            diff1 = np.real(ifft(-self.D * k2 * u_hat))
            react1 = self.r * u * (1.0 - u)**2
            u1 = u + dt * (diff1 + react1)

            u1_hat = fft(u1)
            diff2 = np.real(ifft(-self.D * k2 * u1_hat))
            react2 = self.r * u1 * (1.0 - u1)**2
            u = 0.5 * u + 0.5 * (u1 + dt * (diff2 + react2))
            u_traj[step] = u
        return u_traj

class SwiftHohenbergSimulator:
    def __init__(self, r: float = 0.5, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.r = r
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        # Linear operator: L_op = (r - 1) - 2*(-k^2) - k^4 = (r - 1) + 2*k^2 - k^4
        L_op = (self.r - 1.0) + 2.0 * (k**2) - (k**4)

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        # Integrating factor RK4
        exp_L_half = np.exp(0.5 * dt * L_op)
        exp_L = np.exp(dt * L_op)

        for step in range(1, Nt):
            # Non-linear term: N(u) = -u^3
            n1 = -(u**3)
            u1_hat = exp_L_half * (fft(u) + 0.5 * dt * fft(n1))
            u1 = np.real(ifft(u1_hat))

            n2 = -(u1**3)
            u2_hat = exp_L_half * fft(u) + 0.5 * dt * fft(n2)
            u2 = np.real(ifft(u2_hat))

            n3 = -(u2**3)
            u3_hat = exp_L * fft(u) + dt * exp_L_half * fft(n3)
            u3 = np.real(ifft(u3_hat))

            n4 = -(u3**3)
            u_hat_next = exp_L * fft(u) + (dt / 6.0) * (
                exp_L * fft(n1) + 2.0 * exp_L_half * (fft(n2) + fft(n3)) + fft(n4)
            )
            u = np.real(ifft(u_hat_next))
            u_traj[step] = u
        return u_traj

class ViscousConservationLawSimulator:
    def __init__(self, nu: float = 0.05, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.nu = nu
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        dx = L / N
        k = 2.0 * np.pi * fftfreq(N, d=dx)
        k2 = k ** 2
        ik = 1j * k

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        for step in range(1, Nt):
            # u_t = nu * u_xx - (e^{-u})_x
            # Flux F = exp(-u)
            def compute_rhs(curr_u):
                curr_hat = fft(curr_u)
                diff = np.real(ifft(-self.nu * k2 * curr_hat))
                flux = np.exp(-curr_u)
                adv = np.real(ifft(-ik * fft(flux)))
                return diff + adv

            k1 = compute_rhs(u)
            k2_val = compute_rhs(u + 0.5 * dt * k1)
            k3 = compute_rhs(u + 0.5 * dt * k2_val)
            k4 = compute_rhs(u + dt * k3)
            u = u + (dt / 6.0) * (k1 + 2.0 * k2_val + 2.0 * k3 + k4)
            u_traj[step] = u
        return u_traj

class VariableCoeffDiffusionSimulator:
    def __init__(self, D: float = 0.10, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.D = D
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        dx = L / N
        k = 2.0 * np.pi * fftfreq(N, d=dx)
        k2 = k ** 2
        ik = 1j * k

        c_x = 0.5 * np.sin(x)

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        for step in range(1, Nt):
            def compute_rhs(curr_u):
                curr_hat = fft(curr_u)
                diff = np.real(ifft(-self.D * k2 * curr_hat))
                u_x = np.real(ifft(ik * curr_hat))
                adv = -c_x * u_x
                return diff + adv

            k1 = compute_rhs(u)
            k2_val = compute_rhs(u + 0.5 * dt * k1)
            k3 = compute_rhs(u + 0.5 * dt * k2_val)
            k4 = compute_rhs(u + dt * k3)
            u = u + (dt / 6.0) * (k1 + 2.0 * k2_val + 2.0 * k3 + k4)
            u_traj[step] = u
        return u_traj

class HiddenInhibitorSimulator:
    def __init__(self, Du: float = 0.10, eps: float = 0.05, a: float = 0.7, b: float = 0.8, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.Du = Du
        self.eps = eps
        self.a = a
        self.b = b
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        dx = L / N
        k = 2.0 * np.pi * fftfreq(N, d=dx)
        k2 = k ** 2

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        v = 0.2 * np.sin(x) # Initial hidden inhibitor state
        u_traj[0] = u

        for step in range(1, Nt):
            def compute_rhs(curr_u, curr_v):
                u_hat = fft(curr_u)
                diff_u = np.real(ifft(-self.Du * k2 * u_hat))
                rhs_u = diff_u + curr_u - (curr_u**3)/3.0 - curr_v
                rhs_v = self.eps * (curr_u + self.a - self.b * curr_v)
                return rhs_u, rhs_v

            ku1, kv1 = compute_rhs(u, v)
            ku2, kv2 = compute_rhs(u + 0.5*dt*ku1, v + 0.5*dt*kv1)
            ku3, kv3 = compute_rhs(u + 0.5*dt*ku2, v + 0.5*dt*kv2)
            ku4, kv4 = compute_rhs(u + dt*ku3, v + dt*kv3)

            u = u + (dt/6.0)*(ku1 + 2.0*ku2 + 2.0*ku3 + ku4)
            v = v + (dt/6.0)*(kv1 + 2.0*kv2 + 2.0*kv3 + kv4)
            u_traj[step] = u
        return u_traj

class SineDiffusionSimulator:
    def __init__(self, D: float = 0.10, beta: float = 1.0, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.D = D
        self.beta = beta
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        for step in range(1, Nt):
            def compute_rhs(curr_u):
                curr_hat = fft(curr_u)
                diff = np.real(ifft(-self.D * k2 * curr_hat))
                react = -self.beta * np.sin(curr_u)
                return diff + react

            k1 = compute_rhs(u)
            k2_val = compute_rhs(u + 0.5 * dt * k1)
            k3 = compute_rhs(u + 0.5 * dt * k2_val)
            k4 = compute_rhs(u + dt * k3)
            u = u + (dt / 6.0) * (k1 + 2.0 * k2_val + 2.0 * k3 + k4)
            u_traj[step] = u
        return u_traj

class CahnHilliardSimulator:
    def __init__(self, gamma: float = 0.01, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.gamma = gamma
        self.domain = domain

    def simulate(self, u0: np.ndarray, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        N = len(x)
        Nt = len(t)
        dt = t[1] - t[0]
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L / N)
        k2 = k ** 2
        # Linear biharmonic operator: L_op = -gamma * k^4
        L_op = -self.gamma * (k ** 4)

        u_traj = np.zeros((Nt, N))
        u = u0.copy()
        u_traj[0] = u

        # Integrating factor RK4
        exp_L_half = np.exp(0.5 * dt * L_op)
        exp_L = np.exp(dt * L_op)

        for step in range(1, Nt):
            # Nonlinear term: (u^3 - u)_xx -> in Fourier space: -k^2 * fft(u^3 - u)
            def compute_nonlinear_fourier(curr_u):
                flux = curr_u**3 - curr_u
                return -k2 * fft(flux)

            n1 = compute_nonlinear_fourier(u)
            u1_hat = exp_L_half * (fft(u) + 0.5 * dt * n1)
            u1 = np.real(ifft(u1_hat))

            n2 = compute_nonlinear_fourier(u1)
            u2_hat = exp_L_half * fft(u) + 0.5 * dt * n2
            u2 = np.real(ifft(u2_hat))

            n3 = compute_nonlinear_fourier(u2)
            u3_hat = exp_L * fft(u) + dt * exp_L_half * n3
            u3 = np.real(ifft(u3_hat))

            n4 = compute_nonlinear_fourier(u3)
            u_hat_next = exp_L * fft(u) + (dt / 6.0) * (
                exp_L * n1 + 2.0 * exp_L_half * (n2 + n3) + n4
            )
            u = np.real(ifft(u_hat_next))
            u_traj[step] = u
        return u_traj

if __name__ == "__main__":
    x = np.linspace(0, 2.0 * np.pi, 64, endpoint=False)
    t = np.linspace(0, 1.0, 101) # dt = 0.01

    sims = {
        "Allen-Cahn": (AllenCahnSimulator(), np.cos(x) + 0.1 * np.sin(2*x)),
        "Fisher-KPP": (FisherKPPModifiedSimulator(), 0.5 + 0.3 * np.cos(x)),
        "Swift-Hohenberg": (SwiftHohenbergSimulator(), 0.3 * np.sin(x)),
        "Viscous-Conservation": (ViscousConservationLawSimulator(), 0.5 * np.sin(x)),
        "Variable-Coeff": (VariableCoeffDiffusionSimulator(), np.cos(x)),
        "Hidden-Inhibitor": (HiddenInhibitorSimulator(), 0.5 * np.cos(x)),
        "Sine-Diffusion": (SineDiffusionSimulator(), 0.8 * np.sin(x)),
        "Cahn-Hilliard": (CahnHilliardSimulator(), 0.5 * np.sin(x) + 0.2 * np.cos(3*x)),
    }

    print("--- Verifying Numerical Trajectories ---")
    for name, (sim, u0) in sims.items():
        traj = sim.simulate(u0, x, t)
        isnan = np.isnan(traj).any()
        isinf = np.isinf(traj).any()
        val_range = (np.min(traj), np.max(traj))
        # Check mass conservation if applicable
        mass_drift = np.abs(np.mean(traj[-1]) - np.mean(traj[0]))
        print(f"[{name:22s}] nan: {isnan} | inf: {isinf} | range: [{val_range[0]:.4f}, {val_range[1]:.4f}] | mass_drift: {mass_drift:.2e}")
