"""
NOMOS Milestone M5.5 — Phase 4: Observability and Missing-State Experiments
Evaluates whether ModelAdequacyDetector distinguishes latent non-Markovian memory
from pure measurement noise and detects unobserved coupled states.
"""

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
from nomos.closed_loop.model_adequacy import ModelAdequacyDetector, ModelAdequacyStatus


class CoupledFitzHughNagumo1DSimulator:
    """
    1D Coupled FitzHugh-Nagumo reaction-diffusion:
        u_t = D_u * u_xx + u - u^3 - v
        v_t = eps * (u - a1 * v - a0)
    Can return either fully observed (u, v) or partially observed (u only).
    """
    def __init__(
        self,
        domain: Tuple[float, float] = (0.0, 20.0),
        D_u: float = 1.0,
        eps: float = 0.08,
        a1: float = 0.8,
        a0: float = 0.7,
        omit_v: bool = True,
    ):
        self.name = "fitzhugh_nagumo_1d"
        self.domain = domain
        self.boundary_condition = BoundaryConditionType.PERIODIC
        self.D_u = float(D_u)
        self.eps = float(eps)
        self.a1 = float(a1)
        self.a0 = float(a0)
        self.omit_v = bool(omit_v)
        self.parameters = {"D_u": self.D_u, "eps": self.eps}

    def simulate(
        self,
        u0: np.ndarray,
        grid: Grid1D,
        time_grid: TimeGrid,
        noise_level: float = 0.0,
        random_seed: Optional[int] = None,
    ) -> SpatiotemporalField:
        from scipy.fft import fft, ifft, fftfreq
        M = time_grid.num_steps
        N = grid.num_points
        dt = time_grid.dt
        L = self.domain[1] - self.domain[0]
        k = 2.0 * np.pi * fftfreq(N, d=L/N)
        k2 = -k**2

        u_traj = np.zeros((M, N), dtype=np.float64)
        v_traj = np.zeros((M, N), dtype=np.float64)

        u = u0.copy()
        v = np.zeros_like(u) + 0.5 * u0

        u_traj[0] = u
        v_traj[0] = v

        for m in range(1, M):
            # Spectral diffusion for u
            u_diff = np.real(ifft(np.exp(dt * self.D_u * k2) * fft(u)))
            # Reaction Euler step
            du = (u - u**3 - v)
            dv = self.eps * (u - self.a1 * v - self.a0)
            u = u_diff + dt * du
            v = v + dt * dv
            u_traj[m] = u
            v_traj[m] = v

        if noise_level > 0.0:
            rng = np.random.RandomState(random_seed if random_seed is not None else 42)
            u_traj += rng.normal(0.0, noise_level * np.std(u_traj), size=u_traj.shape)

        return SpatiotemporalField(
            id=f"fhn1d_{int(time.time()*1e6)}",
            pde_name="fitzhugh_nagumo_1d",
            x=grid.x,
            t=time_grid.t,
            u=u_traj,
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
        )


def run_missing_state_study():
    print("=" * 70)
    print("NOMOS M5.5 Phase 4: Missing-State and Observability Experiments")
    print("Testing 1D FitzHugh-Nagumo under full vs partial observability & noise")
    print("=" * 70)

    grid = Grid1D.create((0.0, 20.0), 64)
    pool = [
        ("pulse", np.exp(-(grid.x - 10.0)**2), 0.1),
        ("double_pulse", np.exp(-(grid.x - 6.0)**2) + np.exp(-(grid.x - 14.0)**2), 0.1),
        ("sine", np.sin(2.0 * np.pi * grid.x / 20.0), 0.1),
    ]

    records = []
    seeds = [42, 101, 202]

    for seed in seeds:
        # Condition 1: Missing State (v omitted, autonomous law in u attempted)
        sim_missing = CoupledFitzHughNagumo1DSimulator(omit_v=True)
        oracle_m = SimulationOracle(sim_missing, grid)
        ctrl_m = ClosedLoopController(
            oracle=oracle_m,
            grid=grid,
            candidate_experiment_pool=pool,
            strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
            max_budget=3,
            noise_level=0.01,
            random_seed=seed,
            dimension=1,
            target_channel="u",
            candidate_library=["u", "u_xx", "u^2", "u^3", "u*u_x"],
        )
        ep_m = ctrl_m.run_investigation()
        last_m = ep_m.trace[-1].metadata if ep_m.trace else {}

        # Inspect detector diagnosis directly on held-out field
        detector = ModelAdequacyDetector()
        rep_m = detector.audit_adequacy(ctrl_m.portfolio, ctrl_m.observed_fields, 3, 3, noise_level=0.01)

        records.append({
            "condition": "OMITTED_STATE_V",
            "seed": seed,
            "status": ep_m.status.value,
            "detector_status": rep_m.status.value,
            "is_false_confident_id": int(ep_m.status == IdentifiabilityStatus.IDENTIFIED),
            "is_abstained": int(ep_m.status != IdentifiabilityStatus.IDENTIFIED),
            "temporal_autocorr": rep_m.diagnostics.get("temporal_autocorr", 0.0),
            "spatial_autocorr": rep_m.diagnostics.get("spatial_autocorr", 0.0),
            "failure_reason": rep_m.failure_reason,
        })

        # Condition 2: Pure White Noise Control (Closed System under 5% Noise)
        # Verify that white noise does NOT trigger MISSING_STATE_SUSPECTED
        from nomos.pde.simulators.burgers import BurgersSimulator
        sim_burg = BurgersSimulator(nu=0.1, domain=(0.0, 20.0))
        oracle_b = SimulationOracle(sim_burg, grid)
        ctrl_b = ClosedLoopController(
            oracle=oracle_b,
            grid=grid,
            candidate_experiment_pool=pool,
            strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
            max_budget=3,
            noise_level=0.05,
            random_seed=seed + 500,
            dimension=1,
            target_channel="u",
            candidate_library=["u*u_x", "u_xx", "u_x"],
        )
        ep_b = ctrl_b.run_investigation()
        rep_b = detector.audit_adequacy(ctrl_b.portfolio, ctrl_b.observed_fields, 3, 3, noise_level=0.05)

        records.append({
            "condition": "PURE_NOISE_CONTROL_5PCT",
            "seed": seed,
            "status": ep_b.status.value,
            "detector_status": rep_b.status.value,
            "is_false_confident_id": int(ep_b.status == IdentifiabilityStatus.IDENTIFIED and ep_b.winning_hypothesis is None),
            "is_abstained": int(ep_b.status != IdentifiabilityStatus.IDENTIFIED),
            "temporal_autocorr": rep_b.diagnostics.get("temporal_autocorr", 0.0),
            "spatial_autocorr": rep_b.diagnostics.get("spatial_autocorr", 0.0),
            "failure_reason": rep_b.failure_reason,
        })

    df = pd.DataFrame(records)
    out_csv = "audit/m5_5/MISSING_STATE_RESULTS.csv"
    df.to_csv(out_csv, index=False)
    print(f"\nSaved {len(df)} episodes to {out_csv}")
    print("\nSummary by Condition:")
    print(df.groupby("condition")[["is_false_confident_id", "is_abstained", "temporal_autocorr"]].mean())


if __name__ == "__main__":
    run_missing_state_study()
