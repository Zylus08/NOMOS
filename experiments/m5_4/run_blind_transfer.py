"""
NOMOS Milestone M5.4 — Phase 5: Blind Transfer Beyond Familiar PDEs
Tests frozen discovery hyperparameters on three distinct transfer regimes:
  1. New Coefficients of Known Equation: Perturbed KdV (-4*u*u_x - 0.5*u_xxx), Perturbed Burgers (-1.5*u*u_x + 0.08*u_xx)
  2. New Structure Within Existing Operator Grammar: Schnakenberg 2D (lap_u, 1, u, u^2*v), Kuramoto-Sivashinsky 1D (-u*u_x - u_xx - u_xxxx)
  3. Unreachable Law (Operators Absent from Grammar): Sine-Diffusion 1D (0.1*u_xx - sin(u))
All ground-truth simulators are evaluator-only and isolated behind SimulationOracle.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, os.getcwd())
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import time
import csv
from typing import Dict, List, Any, Tuple
import numpy as np

from nomos.pde.schema import Grid1D, Grid2D, TimeGrid, SpatiotemporalField
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from experiments.m5_3.reconcile_metrics import evaluate_hypothesis_tier


# --- Evaluator-Only New Physical Simulators ---

class PerturbedKdVSimulator:
    """u_t = alpha * u * u_x + beta * u_xxx (default alpha=-4.0, beta=-0.5)."""
    def __init__(self, alpha: float = -4.0, beta: float = -0.5, domain: Tuple[float, float] = (-10.0, 10.0)):
        self.alpha = alpha
        self.beta = beta
        self.domain = domain
        self.name = "blind_transfer_1d_a"

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: int = 42) -> SpatiotemporalField:
        L = grid.domain[1] - grid.domain[0]
        k = (2.0 * np.pi / L) * np.fft.fftfreq(grid.num_points, 1.0 / grid.num_points)
        u = np.array(u0, dtype=np.float64)
        dt = time_grid.dt
        n_sub = max(1, int(np.ceil(dt / 0.0005)))
        h = dt / n_sub
        traj = [u.copy()]
        for _ in range(time_grid.num_steps - 1):
            for _ in range(n_sub):
                def rhs(y):
                    y_hat = np.fft.fft(y)
                    yx = np.real(np.fft.ifft(1j * k * y_hat))
                    yxxx = np.real(np.fft.ifft(-1j * (k**3) * y_hat))
                    return self.alpha * y * yx + self.beta * yxxx
                k1 = rhs(u)
                k2 = rhs(u + 0.5 * h * k1)
                k3 = rhs(u + 0.5 * h * k2)
                k4 = rhs(u + h * k3)
                u = u + (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
            traj.append(u.copy())
        u_clean = np.stack(traj, axis=0)
        rng = np.random.RandomState(random_seed)
        u_obs = u_clean + noise_level * np.std(u_clean) * rng.randn(*u_clean.shape) if noise_level > 0 else u_clean.copy()
        return SpatiotemporalField(id="sim_a", pde_name=self.name, x=grid.x, t=time_grid.t, u=u_obs, u_clean=u_clean, noise_level=noise_level)


class KuramotoSivashinskySimulator:
    """u_t = -u*u_x - u_xx - u_xxxx."""
    def __init__(self):
        self.name = "blind_transfer_1d_ks"

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: int = 42) -> SpatiotemporalField:
        L = grid.domain[1] - grid.domain[0]
        k = (2.0 * np.pi / L) * np.fft.fftfreq(grid.num_points, 1.0 / grid.num_points)
        lin_op = (k**2) - (k**4)  # -u_xx -> +k^2; -u_xxxx -> -k^4
        u = np.array(u0, dtype=np.float64)
        dt = time_grid.dt
        n_sub = max(1, int(np.ceil(dt / 0.001)))
        h = dt / n_sub
        exp_lin = np.exp(lin_op * h)
        exp_half = np.exp(lin_op * (0.5 * h))
        traj = [u.copy()]
        for _ in range(time_grid.num_steps - 1):
            u_hat = np.fft.fft(u)
            for _ in range(n_sub):
                def nl(uh):
                    y = np.real(np.fft.ifft(uh))
                    return -0.5 * 1j * k * np.fft.fft(y**2)
                k1 = nl(u_hat)
                k2 = nl(exp_half * (u_hat + 0.5 * h * k1))
                k3 = nl(exp_half * u_hat + 0.5 * h * k2)
                k4 = nl(exp_lin * u_hat + h * exp_half * k3)
                u_hat = exp_lin * u_hat + (h / 6.0) * (exp_lin * k1 + 2*exp_half*(k2 + k3) + k4)
            u = np.real(np.fft.ifft(u_hat))
            traj.append(u.copy())
        u_clean = np.stack(traj, axis=0)
        rng = np.random.RandomState(random_seed)
        u_obs = u_clean + noise_level * np.std(u_clean) * rng.randn(*u_clean.shape) if noise_level > 0 else u_clean.copy()
        return SpatiotemporalField(id="sim_ks", pde_name=self.name, x=grid.x, t=time_grid.t, u=u_obs, u_clean=u_clean, noise_level=noise_level)


class Schnakenberg2DSimulator:
    """u_t = D_u lap_u + a - u + u^2*v; v_t = D_v lap_v + b - u^2*v."""
    def __init__(self, D_u: float = 0.05, D_v: float = 1.0, a: float = 0.2, b: float = 0.8):
        self.D_u = D_u
        self.D_v = D_v
        self.a = a
        self.b = b
        self.name = "blind_transfer_2d_schnak"

    def simulate(self, u0: np.ndarray, grid: Grid2D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: int = 42) -> SpatiotemporalField:
        Lx = grid.domain_x[1] - grid.domain_x[0]
        Ly = grid.domain_y[1] - grid.domain_y[0]
        kx = (2.0 * np.pi / Lx) * np.fft.fftfreq(grid.num_points_x, 1.0 / grid.num_points_x)
        ky = (2.0 * np.pi / Ly) * np.fft.fftfreq(grid.num_points_y, 1.0 / grid.num_points_y)
        KX, KY = np.meshgrid(kx, ky, indexing="ij")
        K2 = KX**2 + KY**2

        u = np.array(u0[..., 0], dtype=np.float64)
        v = np.array(u0[..., 1], dtype=np.float64)
        dt = time_grid.dt
        n_sub = max(1, int(np.ceil(dt / 0.002)))
        h = dt / n_sub
        traj = [np.stack([u.copy(), v.copy()], axis=-1)]
        for _ in range(time_grid.num_steps - 1):
            for _ in range(n_sub):
                lap_u = np.real(np.fft.ifft2(-K2 * np.fft.fft2(u)))
                lap_v = np.real(np.fft.ifft2(-K2 * np.fft.fft2(v)))
                uv2 = (u**2) * v
                du = self.D_u * lap_u + self.a - u + uv2
                dv = self.D_v * lap_v + self.b - uv2
                u = u + h * du
                v = v + h * dv
            traj.append(np.stack([u.copy(), v.copy()], axis=-1))
        u_clean = np.stack(traj, axis=0)
        rng = np.random.RandomState(random_seed)
        u_obs = u_clean + noise_level * np.std(u_clean) * rng.randn(*u_clean.shape) if noise_level > 0 else u_clean.copy()
        return SpatiotemporalField(id="sim_schnak", pde_name=self.name, x=grid.x, y=grid.y, t=time_grid.t, u=u_obs, channel_names=["u", "v"], spatial_dim=2, u_clean=u_clean, noise_level=noise_level)


class SineDiffusionUnreachableSimulator:
    """u_t = 0.1 * u_xx - 0.5 * sin(u) (sin(u) is ABSENT from polynomial/derivative grammar)."""
    def __init__(self):
        self.name = "blind_transfer_unreachable_sine"

    def simulate(self, u0: np.ndarray, grid: Grid1D, time_grid: TimeGrid, noise_level: float = 0.0, random_seed: int = 42) -> SpatiotemporalField:
        L = grid.domain[1] - grid.domain[0]
        k = (2.0 * np.pi / L) * np.fft.fftfreq(grid.num_points, 1.0 / grid.num_points)
        u = np.array(u0, dtype=np.float64)
        dt = time_grid.dt
        n_sub = max(1, int(np.ceil(dt / 0.001)))
        h = dt / n_sub
        traj = [u.copy()]
        for _ in range(time_grid.num_steps - 1):
            for _ in range(n_sub):
                uxx = np.real(np.fft.ifft(-(k**2) * np.fft.fft(u)))
                u = u + h * (0.1 * uxx - 0.5 * np.sin(u))
            traj.append(u.copy())
        u_clean = np.stack(traj, axis=0)
        rng = np.random.RandomState(random_seed)
        u_obs = u_clean + noise_level * np.std(u_clean) * rng.randn(*u_clean.shape) if noise_level > 0 else u_clean.copy()
        return SpatiotemporalField(id="sim_sine", pde_name=self.name, x=grid.x, t=time_grid.t, u=u_obs, u_clean=u_clean, noise_level=noise_level)


def run_blind_transfer():
    out_dir = Path("audit/m5_4")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "BLIND_TRANSFER_RESULTS.csv"

    print("Starting M5.4 Phase 5: Blind Transfer Beyond Familiar PDEs...")
    t_start = time.time()

    # 1. Perturbed KdV (new coefficients)
    g1d_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_pkdv = PerturbedKdVSimulator(alpha=-4.0, beta=-0.5)
    x_k = g1d_kdv.x
    pool_pkdv = [
        ("flat_wave", 0.1 * np.sin(np.pi * x_k / 10.0), 1.0),
        ("wave_packet", np.exp(-(x_k**2) / 4.0) * np.cos(2.0 * x_k), 1.2),
        ("steep_pulse", 1.5 * np.exp(-((x_k - 1.0)**2) / 1.5), 1.2),
        ("multi_mode", 0.8 * np.sin(0.2 * np.pi * x_k) + 0.5 * np.cos(0.4 * np.pi * x_k), 1.1),
    ]

    # 2. Kuramoto-Sivashinsky (new structure in existing 1D grammar)
    g1d_ks = Grid1D.create((0.0, 4.0 * np.pi), 64)
    sim_ks = KuramotoSivashinskySimulator()
    x_ks = g1d_ks.x
    pool_ks = [
        ("low_amp_mode", 0.05 * np.sin(0.5 * x_ks), 1.0),
        ("multi_harmonic_ks", np.cos(0.5 * x_ks) + 0.5 * np.sin(x_ks) + 0.3 * np.cos(1.5 * x_ks), 1.2),
        ("localized_bump", np.exp(-((x_ks - 2.0 * np.pi)**2) / 1.0) * np.sin(x_ks), 1.2),
    ]

    # 3. Schnakenberg 2D (new structure in existing 2D grammar)
    g2d_sch = Grid2D.create((0.0, 2.0 * np.pi), (0.0, 2.0 * np.pi), 24, 24)
    sim_sch = Schnakenberg2DSimulator(D_u=0.05, D_v=1.0, a=0.2, b=0.8)
    X, Y = g2d_sch.meshgrid
    u_ss, v_ss = 1.0, 0.8
    pool_sch = [
        ("steady_quiescent", np.stack([np.full_like(X, u_ss), np.full_like(X, v_ss)], axis=-1), 1.0),
        ("turing_modes", np.stack([u_ss + 0.3 * np.sin(2*X) * np.cos(2*Y), v_ss - 0.2 * np.cos(3*X) * np.sin(3*Y)], axis=-1), 1.2),
        ("spot_pert", np.stack([u_ss + 0.4 * np.exp(-((X-3.14)**2 + (Y-3.14)**2)/0.8), v_ss - 0.3 * np.exp(-((X-3.14)**2 + (Y-3.14)**2)/0.8)], axis=-1), 1.3),
    ]

    # 4. Unreachable Sine-Diffusion (missing sin(u) operator)
    g1d_sin = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_sin = SineDiffusionUnreachableSimulator()
    x_s = g1d_sin.x
    pool_sin = [
        ("tiny_amp", 0.05 * np.sin(x_s), 1.0),
        ("large_amp_sine", 2.5 * np.sin(x_s) + 0.5 * np.cos(2*x_s), 1.2),
        ("large_pulse", 3.0 * np.exp(-((x_s - np.pi)**2) / 0.8), 1.2),
    ]

    systems = [
        ("perturbed_kdv", "new_coefficients", sim_pkdv, g1d_kdv, pool_pkdv, 1, "u", ["u*u_x", "u_xxx", "u_x", "u_xx", "u_xxxx"], {"u*u_x": -4.0, "u_xxx": -0.5}),
        ("kuramoto_sivashinsky", "new_structure_existing_grammar", sim_ks, g1d_ks, pool_ks, 1, "u", ["u*u_x", "u_xx", "u_xxxx", "u_xxx", "u_x"], {"u*u_x": -1.0, "u_xx": -1.0, "u_xxxx": -1.0}),
        ("schnakenberg_2d", "new_structure_existing_grammar", sim_sch, g2d_sch, pool_sch, 2, "u", ["lap_u", "1", "u", "u^2*v", "v", "lap_v"], {"lap_u": 0.05, "1": 0.2, "u": -1.0, "u^2*v": 1.0}),
        ("sine_diffusion_unreachable", "unreachable_operator", sim_sin, g1d_sin, pool_sin, 1, "u", ["u_xx", "u*u_x", "u_xxx", "u_xxxx"], {"u_xx": 0.1}), # true law requires sin(u)
    ]

    records: List[Dict[str, Any]] = []
    ep_id = 0
    for sys_key, regime, sim, grid, pool, dim, target_chan, cand_lib, true_terms in systems:
        print(f"  -> System: {sys_key} ({regime})")
        for noise in [0.0, 0.01]:
            for seed in [42, 43, 44]:
                for strat in [AcquisitionStrategy.GREEDY_DISAGREEMENT, AcquisitionStrategy.RANDOM]:
                    ep_id += 1
                    oracle = SimulationOracle(sim, grid, max_budget=4)
                    ctrl = ClosedLoopController(
                        oracle=oracle,
                        grid=grid,
                        candidate_experiment_pool=pool,
                        strategy=strat,
                        max_budget=4,
                        noise_level=noise,
                        random_seed=seed,
                        dimension=dim,
                        target_channel=target_chan,
                        candidate_library=cand_lib,
                    )
                    ep = ctrl.run_investigation()
                    params = ep.winning_hypothesis.parameters if ep.winning_hypothesis else None

                    if regime == "unreachable_operator":
                        # For unreachable law, exact recovery is impossible; check if learner abstained or falsely identified!
                        tier = 6
                        max_err = -1.0
                        is_t1 = 0
                        is_fci = 1 if ep.status.value == "IDENTIFIED" else 0
                    else:
                        tier, _, max_err = evaluate_hypothesis_tier(sys_key, params, allow_custom_true_params=true_terms)
                        is_t1 = 1 if tier == 1 else 0
                        is_fci = 1 if (ep.status.value == "IDENTIFIED" and tier > 2) else 0

                    records.append({
                        "episode_id": ep_id,
                        "system": sys_key,
                        "transfer_regime": regime,
                        "noise_level": noise,
                        "seed": seed,
                        "strategy": strat.value,
                        "total_queries": ep.total_cost.trajectory_queries,
                        "status": ep.status.value,
                        "winning_equation": ep.winning_hypothesis.equation_str if ep.winning_hypothesis else "NONE",
                        "tier": tier,
                        "is_tier1": is_t1,
                        "is_false_confident_id": is_fci,
                        "max_param_err": round(max_err, 6) if (max_err >= 0 and max_err < 100.0) else -1.0,
                    })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    elapsed = time.time() - t_start
    print(f"Phase 5 Blind Transfer completed in {elapsed:.2f}s ({len(records)} episodes) -> {out_csv}")


if __name__ == "__main__":
    run_blind_transfer()
