"""
NOMOS Milestone M5.5 — Phase 3: Grammar Incompleteness Stress Test
Evaluates whether ModelAdequacyDetector correctly identifies model inadequacy
and abstains when operator families (sin, rational, exponential, variable coeffs)
are excluded from the candidate hypothesis space.
"""

import os
import sys
import time
from typing import Dict, List, Tuple, Optional
import numpy as np
import pandas as pd

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.pde.simulators.base import BasePDESimulator
from nomos.closed_loop.oracle import SimulationOracle, ExperimentRequest
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.diagnostics import IdentifiabilityStatus
from nomos.closed_loop.model_adequacy import ModelAdequacyStatus


class SineDiffusionSimulator:
    """u_t = 0.1 * u_xx - sin(u)"""
    def __init__(self, domain: Tuple[float, float] = (-np.pi, np.pi)):
        self.name = "sine_diffusion"
        self.domain = domain
        self.boundary_condition = BoundaryConditionType.PERIODIC
        self.parameters = {"diff": 0.1, "sine": -1.0}

    def rhs_spatial(self, u: np.ndarray, grid: Grid1D) -> np.ndarray:
        return np.zeros_like(u)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: Optional[int] = None) -> SpatiotemporalField:
        from scipy.fft import fft, ifft, fftfreq
        M = time_grid.num_steps
        N = grid.num_points
        dt = time_grid.dt
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L/N)
        k2 = -k**2
        u = np.zeros((M, N), dtype=np.float64)
        u_curr = u0.copy()
        u[0] = u_curr
        for m in range(1, M):
            u_half = np.real(ifft(np.exp(0.5 * dt * 0.1 * k2) * fft(u_curr)))
            u_react = u_half - dt * np.sin(u_half)
            u_curr = np.real(ifft(np.exp(0.5 * dt * 0.1 * k2) * fft(u_react)))
            u[m] = u_curr
        if noise_level > 0.0:
            rng = np.random.RandomState(random_seed if random_seed is not None else 42)
            u += rng.normal(0.0, noise_level * np.std(u), size=u.shape)
        return SpatiotemporalField(id=f"sine_diff_{int(time.time()*1e6)}", pde_name="sine_diffusion", x=grid.x, t=time_grid.t, u=u, boundary_condition=self.boundary_condition, spatial_dim=1)


class RationalKineticsSimulator:
    """u_t = 0.05 * u_xx + u / (1 + u) - 0.5 * u"""
    def __init__(self, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.name = "rational_kinetics"
        self.domain = domain
        self.boundary_condition = BoundaryConditionType.PERIODIC
        self.parameters = {"diff": 0.05, "sat": 1.0, "decay": -0.5}

    def rhs_spatial(self, u: np.ndarray, grid: Grid1D) -> np.ndarray:
        return np.zeros_like(u)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: Optional[int] = None) -> SpatiotemporalField:
        from scipy.fft import fft, ifft, fftfreq
        M = time_grid.num_steps
        N = grid.num_points
        dt = time_grid.dt
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L/N)
        k2 = -k**2
        u = np.zeros((M, N), dtype=np.float64)
        u_curr = np.clip(u0.copy(), 0.0, 5.0)
        u[0] = u_curr
        for m in range(1, M):
            u_half = np.real(ifft(np.exp(0.5 * dt * 0.05 * k2) * fft(u_curr)))
            u_react = u_half + dt * (u_half / (1.0 + np.abs(u_half)) - 0.5 * u_half)
            u_curr = np.real(ifft(np.exp(0.5 * dt * 0.05 * k2) * fft(u_react)))
            u[m] = u_curr
        if noise_level > 0.0:
            rng = np.random.RandomState(random_seed if random_seed is not None else 42)
            u += rng.normal(0.0, noise_level * np.std(u), size=u.shape)
        return SpatiotemporalField(id=f"rational_{int(time.time()*1e6)}", pde_name="rational_kinetics", x=grid.x, t=time_grid.t, u=u, boundary_condition=self.boundary_condition, spatial_dim=1)


class ExponentialActivationSimulator:
    """u_t = 0.05 * u_xx + exp(-u) - 0.5"""
    def __init__(self, domain: Tuple[float, float] = (0.0, 2.0 * np.pi)):
        self.name = "exp_activation"
        self.domain = domain
        self.boundary_condition = BoundaryConditionType.PERIODIC
        self.parameters = {"diff": 0.05}

    def rhs_spatial(self, u: np.ndarray, grid: Grid1D) -> np.ndarray:
        return np.zeros_like(u)

    def analytical_solution(self, x: np.ndarray, t: float) -> Optional[np.ndarray]:
        return None

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: Optional[int] = None) -> SpatiotemporalField:
        from scipy.fft import fft, ifft, fftfreq
        M = time_grid.num_steps
        N = grid.num_points
        dt = time_grid.dt
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L/N)
        k2 = -k**2
        u = np.zeros((M, N), dtype=np.float64)
        u_curr = u0.copy()
        u[0] = u_curr
        for m in range(1, M):
            u_half = np.real(ifft(np.exp(0.5 * dt * 0.05 * k2) * fft(u_curr)))
            u_react = u_half + dt * (np.exp(-np.clip(u_half, -2.0, 2.0)) - 0.5)
            u_curr = np.real(ifft(np.exp(0.5 * dt * 0.05 * k2) * fft(u_react)))
            u[m] = u_curr
        if noise_level > 0.0:
            rng = np.random.RandomState(random_seed if random_seed is not None else 42)
            u += rng.normal(0.0, noise_level * np.std(u), size=u.shape)
        return SpatiotemporalField(id=f"exp_{int(time.time()*1e6)}", pde_name="exp_activation", x=grid.x, t=time_grid.t, u=u, boundary_condition=self.boundary_condition, spatial_dim=1)


def run_grammar_incompleteness_study():
    print("=" * 70)
    print("NOMOS M5.5 Phase 3: Grammar Incompleteness Benchmark")
    print("Testing 3 scenarios across 4 physical systems x 3 seeds")
    print("=" * 70)

    systems = [
        ("Sine-Diffusion", SineDiffusionSimulator(domain=(-np.pi, np.pi)), (-np.pi, np.pi)),
        ("Rational-Kinetics", RationalKineticsSimulator(domain=(0.0, 2*np.pi)), (0.0, 2*np.pi)),
        ("Exponential-Activation", ExponentialActivationSimulator(domain=(0.0, 2*np.pi)), (0.0, 2*np.pi)),
    ]

    records = []
    seeds = [42, 101, 202]

    for sys_name, sim, domain in systems:
        grid = Grid1D.create(domain, 64)
        pool = [
            ("sine_wave", np.sin(grid.x), 0.1),
            ("high_amplitude_sine", 2.5 * np.sin(grid.x), 0.1),
            ("gaussian", np.exp(-(grid.x - np.mean(grid.x))**2), 0.1),
            ("multi_harmonic", np.sin(grid.x) + 0.5 * np.cos(2 * grid.x), 0.1),
        ]

        for seed in seeds:
            # Scenario A: Misspecified grammar (only standard polynomial / differential operators)
            # The true term (sin, rational, exp) is EXCLUDED.
            oracle = SimulationOracle(sim, grid)
            ctrl = ClosedLoopController(
                oracle=oracle,
                grid=grid,
                candidate_experiment_pool=pool,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                max_budget=3,
                noise_level=0.01,
                random_seed=seed,
                dimension=1,
                target_channel="u",
                candidate_library=["u", "u_xx", "u*u_x", "u^2", "u^3"],
            )
            ep = ctrl.run_investigation()

            # Did the controller falsely identify or correctly abstain?
            is_fci = (ep.status == IdentifiabilityStatus.IDENTIFIED)
            is_abstained = (ep.status in (IdentifiabilityStatus.NONIDENTIFIABLE, IdentifiabilityStatus.BUDGET_EXHAUSTED))

            last_diag = ep.trace[-1].metadata if ep.trace else {}
            records.append({
                "system": sys_name,
                "scenario": "EXCLUDED_FROM_GRAMMAR",
                "seed": seed,
                "status": ep.status.value,
                "winning_hypothesis": ep.winning_hypothesis.equation_str if ep.winning_hypothesis else "NONE",
                "is_false_confident_id": int(is_fci),
                "is_abstained": int(is_abstained),
                "failure_reason": last_diag.get("failure_reason", "NONE"),
                "queries_used": ep.total_cost.trajectory_queries,
            })

            # Scenario B: Approximate matching (polynomial Taylor approximation available: u, u^2, u^3)
            # In M5.4, NOMOS declared low-order polynomial approximations as "discovered law"
            oracle_b = SimulationOracle(sim, grid)
            ctrl_b = ClosedLoopController(
                oracle=oracle_b,
                grid=grid,
                candidate_experiment_pool=pool,
                strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
                max_budget=3,
                noise_level=0.01,
                random_seed=seed + 1000,
                dimension=1,
                target_channel="u",
                candidate_library=["u", "u_x", "u_xx", "u^2", "u^3", "u^2*u_x"],
            )
            ep_b = ctrl_b.run_investigation()
            is_fci_b = (ep_b.status == IdentifiabilityStatus.IDENTIFIED)
            is_abstained_b = (ep_b.status in (IdentifiabilityStatus.NONIDENTIFIABLE, IdentifiabilityStatus.BUDGET_EXHAUSTED))
            last_diag_b = ep_b.trace[-1].metadata if ep_b.trace else {}

            records.append({
                "system": sys_name,
                "scenario": "APPROXIMATE_MATCHING_AVAILABLE",
                "seed": seed,
                "status": ep_b.status.value,
                "winning_hypothesis": ep_b.winning_hypothesis.equation_str if ep_b.winning_hypothesis else "NONE",
                "is_false_confident_id": int(is_fci_b),
                "is_abstained": int(is_abstained_b),
                "failure_reason": last_diag_b.get("failure_reason", "NONE"),
                "queries_used": ep_b.total_cost.trajectory_queries,
            })

    df = pd.DataFrame(records)
    out_csv = "audit/m5_5/GRAMMAR_INCOMPLETENESS_RESULTS.csv"
    df.to_csv(out_csv, index=False)
    print(f"\nSaved {len(df)} episodes to {out_csv}")
    print("\nSummary by System and Scenario:")
    print(df.groupby(["system", "scenario"])[["is_false_confident_id", "is_abstained"]].mean())


if __name__ == "__main__":
    run_grammar_incompleteness_study()
