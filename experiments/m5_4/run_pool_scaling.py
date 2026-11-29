"""
NOMOS Milestone M5.4 — Phase 3: Candidate-Pool Scaling
Constructs deduplicated, physically valid candidate pools of sizes K in {4, 8, 16, 32}
with fixed K_info = 2 (informative fraction 0.50 -> 0.25 -> 0.125 -> 0.0625).
Compares theoretical random hit probabilities against empirical hit rates and Tier 1 recovery.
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

from nomos.pde.schema import Grid1D, Grid2D
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.controller import ClosedLoopController
from experiments.m5_3.reconcile_metrics import evaluate_hypothesis_tier

from nomos.pde.simulators.burgers import BurgersSimulator
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.gray_scott import GrayScottSimulator
from nomos.pde.simulators.navier_stokes_2d import NavierStokes2DSimulator


def deduplicate_pool(candidates: List[Tuple[str, np.ndarray, float, bool]], min_l2: float = 1e-3) -> List[Tuple[str, np.ndarray, float, bool]]:
    """Ensure no physically duplicate initial conditions exist in the pool."""
    unique: List[Tuple[str, np.ndarray, float, bool]] = []
    for lbl, u0, cost, is_info in candidates:
        arr = np.asarray(u0, dtype=np.float64)
        if not np.all(np.isfinite(arr)):
            continue
        is_dup = False
        for _, u_ex, _, _ in unique:
            dist = float(np.sqrt(np.mean((arr - u_ex) ** 2)))
            if dist < min_l2:
                is_dup = True
                break
        if not is_dup:
            unique.append((lbl, arr, cost, is_info))
    return unique


def build_scaled_kdv_pool(sim: KdVSimulator, grid: Grid1D, K: int) -> Tuple[List[Tuple[str, np.ndarray, float]], Dict[str, bool]]:
    x = grid.x
    info_cands = [
        ("2soliton_collision_a", sim.analytical_1soliton(x, 0.0, c=4.0, x0=-4.0) + sim.analytical_1soliton(x, 0.0, c=2.0, x0=2.0), 1.2, True),
        ("wave_packet_a", np.exp(-(x**2) / 4.0) * np.cos(2.0 * x), 1.2, True),
    ]
    uninfo_cands = []
    # Single solitons with distinct velocities and shifts (each satisfies u_t = -c u_x)
    idx = 0
    for c_val in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
        for x0_val in [-3.0, -1.5, 0.0, 1.5, 3.0]:
            idx += 1
            u0 = sim.analytical_1soliton(x, 0.0, c=c_val, x0=x0_val)
            uninfo_cands.append((f"soliton_c{c_val}_x{x0_val}", u0, 1.0, False))

    pool_full = [uninfo_cands[0]] + info_cands + uninfo_cands[1:]
    dedup = deduplicate_pool(pool_full)[:K]
    # Keep index 0 uninformative, place informative states after index 0
    # Ensure exact K_info = 2 in pool
    info_sel = [c for c in dedup if c[3]]
    uninfo_sel = [c for c in dedup if not c[3]]
    if len(info_sel) < 2:
        info_sel = info_cands
    combined = [uninfo_sel[0]] + uninfo_sel[1:K-2] + info_sel[:2]
    labels_map = {lbl: is_info for lbl, _, _, is_info in combined}
    pool = [(lbl, u0, cost) for lbl, u0, cost, _ in combined]
    return pool, labels_map


def build_scaled_burgers_pool(sim: BurgersSimulator, grid: Grid1D, K: int) -> Tuple[List[Tuple[str, np.ndarray, float]], Dict[str, bool]]:
    x = grid.x
    info_cands = [
        ("steep_pulse_a", np.exp(-((x - np.pi)**2) / 0.5), 1.2, True),
        ("multi_harmonic_a", np.sin(x) + 0.5 * np.cos(2.0 * x), 1.1, True),
    ]
    uninfo_cands = []
    # Weak sinusoidal waves (quasi-linear decay, weak nonlinear advection)
    for amp in [0.05, 0.08, 0.10, 0.12, 0.15, 0.18]:
        for k_freq in [1, 2, 3, 4, 5]:
            u0 = amp * np.sin(k_freq * x)
            uninfo_cands.append((f"weak_sin_a{amp}_k{k_freq}", u0, 1.0, False))

    combined = [uninfo_cands[0]] + uninfo_cands[1:K-2] + info_cands
    dedup = deduplicate_pool(combined)[:K]
    labels_map = {lbl: is_info for lbl, _, _, is_info in dedup}
    pool = [(lbl, u0, cost) for lbl, u0, cost, _ in dedup]
    return pool, labels_map


def build_scaled_gray_scott_pool(sim: GrayScottSimulator, grid: Grid2D, K: int) -> Tuple[List[Tuple[str, np.ndarray, float]], Dict[str, bool]]:
    X, Y = grid.meshgrid
    Nx, Ny = grid.num_points_x, grid.num_points_y
    u0_default = sim.default_initial_condition(grid)
    u2 = np.ones((Nx, Ny))
    v2 = np.zeros((Nx, Ny))
    mask1 = (np.abs(X - 0.8) < 0.2) & (np.abs(Y - 0.8) < 0.2)
    mask2 = (np.abs(X - 1.7) < 0.2) & (np.abs(Y - 1.7) < 0.2)
    u2[mask1 | mask2] = 0.5
    v2[mask1 | mask2] = 0.25
    u0_dual = np.stack([u2, v2], axis=-1)

    info_cands = [
        ("single_spot", u0_default, 1.2, True),
        ("dual_spots", u0_dual, 1.5, True),
    ]
    uninfo_cands = []
    # Pure u-channel perturbations with v=0 (since v=0 everywhere, reaction u*v^2 = 0 identically)
    for idx in range(32):
        amp = 0.01 * (idx + 1)
        kx = (idx % 4) + 1
        ky = (idx // 4) + 1
        u_pert = np.ones((Nx, Ny)) - amp * np.sin(2.0 * np.pi * kx * X / 2.5) * np.cos(2.0 * np.pi * ky * Y / 2.5)
        v_zero = np.zeros((Nx, Ny))
        uninfo_cands.append((f"unreactive_v0_m{idx}", np.stack([u_pert, v_zero], axis=-1), 1.0, False))

    combined = [uninfo_cands[0]] + uninfo_cands[1:K-2] + info_cands
    dedup = deduplicate_pool(combined)[:K]
    labels_map = {lbl: is_info for lbl, _, _, is_info in dedup}
    pool = [(lbl, u0, cost) for lbl, u0, cost, _ in dedup]
    return pool, labels_map


def build_scaled_navier_stokes_pool(sim: NavierStokes2DSimulator, grid: Grid2D, K: int) -> Tuple[List[Tuple[str, np.ndarray, float]], Dict[str, bool]]:
    X, Y = grid.meshgrid
    om_merger = np.exp(-((X - 2.5)**2 + (Y - 3.14)**2) / 0.5) + np.exp(-((X - 3.7)**2 + (Y - 3.14)**2) / 0.5)
    om_dipole = np.exp(-((X - 2.5)**2 + (Y - 3.14)**2) / 0.5) - np.exp(-((X - 3.7)**2 + (Y - 3.14)**2) / 0.5)

    info_cands = [
        ("vortex_merger", om_merger, 1.5, True),
        ("vortex_dipole", om_dipole, 1.5, True),
    ]
    uninfo_cands = []
    # Pure Taylor-Green modes of varying wavenumbers and amplitudes (advection identically 0)
    for k_mode in range(1, 7):
        for amp in [0.5, 1.0, 1.5, 2.0, 2.5]:
            om_tg = 2.0 * k_mode * amp * np.cos(k_mode * X) * np.cos(k_mode * Y)
            uninfo_cands.append((f"tg_k{k_mode}_a{amp}", om_tg, 1.0, False))

    combined = [uninfo_cands[0]] + uninfo_cands[1:K-2] + info_cands
    dedup = deduplicate_pool(combined)[:K]
    labels_map = {lbl: is_info for lbl, _, _, is_info in dedup}
    pool = [(lbl, u0, cost) for lbl, u0, cost, _ in dedup]
    return pool, labels_map


def run_pool_scaling():
    out_dir = Path("audit/m5_4")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "POOL_SCALING_RESULTS.csv"

    print("Starting M5.4 Phase 3: Candidate-Pool Scaling (K = 4, 8, 16, 32)...")
    t_start = time.time()

    g1d_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))

    g1d_burg = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_burg = BurgersSimulator(nu=0.05)

    g2d_gs = Grid2D.create((0.0, 2.5), (0.0, 2.5), 32, 32)
    sim_gs = GrayScottSimulator(D_u=0.16, D_v=0.08, F=0.035, k=0.060)

    g2d_ns = Grid2D.create((0.0, 2.0 * np.pi), (0.0, 2.0 * np.pi), 32, 32)
    sim_ns = NavierStokes2DSimulator(nu=0.02)

    systems = [
        ("kdv", sim_kdv, g1d_kdv, build_scaled_kdv_pool, 1, "u", ["u*u_x", "u_xxx", "u_x", "u_xx", "u_xxxx"]),
        ("burgers", sim_burg, g1d_burg, build_scaled_burgers_pool, 1, "u", ["u*u_x", "u_xx", "u_xxx", "u_x", "u_xxxx"]),
        ("gray_scott", sim_gs, g2d_gs, build_scaled_gray_scott_pool, 2, "v", ["lap_v", "u*v^2", "v", "u", "1"]),
        ("navier_stokes", sim_ns, g2d_ns, build_scaled_navier_stokes_pool, 2, "omega", ["lap_omega", "advection_omega", "1", "omega"]),
    ]

    K_values = [4, 8, 16, 32]
    seeds = [42, 43, 44]
    noise_levels = [0.0, 0.01]
    strategies = [
        AcquisitionStrategy.GREEDY_DISAGREEMENT,
        AcquisitionStrategy.RANDOM,
        AcquisitionStrategy.FIXED,
    ]
    max_budget = 4

    records: List[Dict[str, Any]] = []
    ep_id = 0

    for sys_key, sim, grid, pool_fn, dim, target_chan, cand_lib in systems:
        for K in K_values:
            pool, labels_map = pool_fn(sim, grid, K)
            K_actual = len(pool)
            K_info = sum(1 for v in labels_map.values() if v)
            # Theoretical random probability for M=3 adaptive draws with replacement
            p_theo_hit = 1.0 - ((K_actual - K_info) / K_actual) ** 3

            print(f"  -> {sys_key} | K={K_actual} (K_info={K_info}, f={K_info/K_actual:.3f}, P_theo={p_theo_hit:.3f})")

            for noise in noise_levels:
                for seed in seeds:
                    for strat in strategies:
                        ep_id += 1
                        oracle = SimulationOracle(sim, grid, max_budget=max_budget)
                        ctrl = ClosedLoopController(
                            oracle=oracle,
                            grid=grid,
                            candidate_experiment_pool=pool,
                            strategy=strat,
                            max_budget=max_budget,
                            noise_level=noise,
                            random_seed=seed,
                            dimension=dim,
                            target_channel=target_chan,
                            candidate_library=cand_lib,
                        )
                        ep = ctrl.run_investigation()
                        params = ep.winning_hypothesis.parameters if ep.winning_hypothesis else None
                        tier, _, max_err = evaluate_hypothesis_tier(sys_key, params)
                        is_t1 = 1 if tier == 1 else 0
                        is_fci = 1 if (ep.status.value == "IDENTIFIED" and tier > 2) else 0

                        # Check evaluator-only label: did the agent actually query an informative state?
                        queried_cands = [step.selected_experiment for step in ep.trace]
                        hit_info = 1 if any(labels_map.get(c, False) for c in queried_cands) else 0

                        records.append({
                            "episode_id": ep_id,
                            "system": sys_key,
                            "K": K_actual,
                            "K_info": K_info,
                            "informative_fraction": round(K_info / K_actual, 4),
                            "theoretical_random_hit_prob": round(p_theo_hit, 4),
                            "noise_level": noise,
                            "seed": seed,
                            "strategy": strat.value,
                            "hit_informative_experiment": hit_info,
                            "total_queries": ep.total_cost.trajectory_queries,
                            "status": ep.status.value,
                            "tier": tier,
                            "is_tier1": is_t1,
                            "is_false_confident_id": is_fci,
                            "compute_time_s": round(ep.duration_seconds, 4),
                        })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    elapsed = time.time() - t_start
    print(f"Phase 3 Pool Scaling completed in {elapsed:.2f}s ({len(records)} episodes) -> {out_csv}")


if __name__ == "__main__":
    run_pool_scaling()
