"""
NOMOS Milestone M5.4 — Phase 9: Mechanism Ablations
Isolates the causal contribution of each component of NOMOS:
  1. full_system (baseline: greedy_disagreement, top-2 active, multi-field validation, BIC stopping, WSINDy+Beam+Submodels)
  2. all_active_disagreement (pairwise disagreement over all active hypotheses instead of top-2)
  3. random_acquisition (replace divergence scoring with uniform random)
  4. rollout_acquisition (replace 1-step RHS divergence with 5-step RK2 rollout)
  5. single_field_validation (validate only on newest field instead of all observed fields)
  6. no_bic_stopping (disable early BIC/identifiability stopping, always run full budget)
  7. wsindy_only (disable parsimonious sub-models and beam search; WSINDy thresholds only)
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
from nomos.closed_loop.acquisition import AcquisitionStrategy, ExperimentAcquisitionEngine
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.diagnostics import IdentifiabilityStatus, IdentifiabilityAuditor
from nomos.closed_loop.portfolio import ScientificHypothesis
from nomos.pde.weak_form import WeakFormPDEDiscovery
from nomos.pde.weak_form_2d import WeakForm2DPDEDiscovery
from experiments.m5_3.reconcile_metrics import evaluate_hypothesis_tier

from nomos.pde.simulators.burgers import BurgersSimulator
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.gray_scott import GrayScottSimulator
from nomos.pde.simulators.fitzhugh_nagumo import FitzHughNagumoSimulator
from nomos.pde.simulators.navier_stokes_2d import NavierStokes2DSimulator

from experiments.m5.run_m5_benchmarks import (
    build_kdv_pool,
    build_burgers_pool,
    build_gray_scott_pool,
    build_fitzhugh_nagumo_pool,
    build_navier_stokes_pool,
)


class AblatedController(ClosedLoopController):
    """Subclass of ClosedLoopController supporting targeted mechanism ablations."""

    def __init__(self, *args, ablation_mode: str = "full_system", **kwargs):
        super().__init__(*args, **kwargs)
        self.ablation_mode = ablation_mode

    def _generate_initial_hypotheses(self, field, source_tag: str = "initial"):
        if self.ablation_mode != "wsindy_only":
            return super()._generate_initial_hypotheses(field, source_tag=source_tag)

        # WSINDy-only ablation: no Beam Search, no parsimonious sub-models
        if self.dimension == 1:
            for thresh in [0.015, 0.045, 0.12]:
                wsindy = WeakFormPDEDiscovery(num_test_functions=80, threshold=thresh, random_seed=self.random_seed)
                res_w = wsindy.fit(field)
                if res_w.coefficients:
                    h_wsindy = ScientificHypothesis(
                        id=f"hyp_wsindy_{'_'.join(sorted(res_w.coefficients.keys()))}",
                        equation_str=res_w.discovered_equation,
                        features=res_w.feature_names,
                        parameters=res_w.coefficients.copy(),
                        complexity=len(res_w.coefficients) * 2,
                        origin=f"wsindy_thresh_{thresh}_{source_tag}",
                        train_mse=res_w.residual_norm**2,
                        val_mse=res_w.residual_norm**2,
                        bic=float(len(field.u.flatten()) * np.log(res_w.residual_norm**2 + 1e-12) + len(res_w.coefficients) * np.log(len(field.u.flatten()))),
                    )
                    self._register_or_update_hypothesis(h_wsindy)
        else:
            for thresh in [0.015, 0.045, 0.12]:
                engine2d = WeakForm2DPDEDiscovery(num_test_functions=70, threshold=thresh, random_seed=self.random_seed)
                res2d = engine2d.fit_channel(field, self.target_channel, self.candidate_library)
                if res2d.coefficients:
                    h2d = ScientificHypothesis(
                        id=f"hyp_wsindy2d_{'_'.join(sorted(res2d.coefficients.keys()))}",
                        equation_str=res2d.discovered_equation,
                        features=res2d.feature_names,
                        parameters=res2d.coefficients.copy(),
                        complexity=len(res2d.coefficients) * 2,
                        origin=f"wsindy2d_thresh_{thresh}_{source_tag}",
                        train_mse=res2d.residual_norm**2,
                        val_mse=res2d.residual_norm**2,
                        bic=float(len(field.u.flatten()) * np.log(res2d.residual_norm**2 + 1e-12) + len(res2d.coefficients) * np.log(len(field.u.flatten()))),
                    )
                    self._register_or_update_hypothesis(h2d)

    def _update_and_validate_hypotheses(self, new_field, experiment_id: str, iteration: int = 1):
        if self.ablation_mode != "single_field_validation":
            return super()._update_and_validate_hypotheses(new_field, experiment_id, iteration=iteration)

        # Single-field validation ablation: only validate against newest field
        orig_fields = self.observed_fields
        self.observed_fields = [new_field]
        res = super()._update_and_validate_hypotheses(new_field, experiment_id, iteration=iteration)
        self.observed_fields = orig_fields
        return res


class NoStoppingAuditor(IdentifiabilityAuditor):
    """Disables early BIC/identifiability stopping until budget is exhausted."""

    def audit_portfolio(self, portfolio, query_count: int, max_budget: int):
        status, winner, diag = super().audit_portfolio(portfolio, query_count, max_budget)
        if query_count < max_budget and status == IdentifiabilityStatus.IDENTIFIED:
            return IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS, winner, diag
        return status, winner, diag


def run_mechanism_ablations():
    out_dir = Path("audit/m5_4")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "MECHANISM_ABLATIONS_RESULTS.csv"

    print("Starting M5.4 Phase 9: Mechanism Ablations...")
    t_start = time.time()

    g1d_kdv = Grid1D.create((-10.0, 10.0), 128)
    sim_kdv = KdVSimulator(domain=(-10.0, 10.0))

    g1d_burg = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_burg = BurgersSimulator(nu=0.05)

    g2d_gs = Grid2D.create((0.0, 2.5), (0.0, 2.5), 32, 32)
    sim_gs = GrayScottSimulator(D_u=0.16, D_v=0.08, F=0.035, k=0.060)

    g2d_fhn = Grid2D.create((-10.0, 10.0), (-10.0, 10.0), 32, 32)
    sim_fhn = FitzHughNagumoSimulator(D_u=1.0, D_v=0.0, eps=0.05, a1=0.5, a0=0.0)

    g2d_ns = Grid2D.create((0.0, 2.0 * np.pi), (0.0, 2.0 * np.pi), 32, 32)
    sim_ns = NavierStokes2DSimulator(nu=0.02)

    systems = [
        ("kdv", sim_kdv, g1d_kdv, build_kdv_pool(sim_kdv, g1d_kdv), 1, "u", ["u*u_x", "u_xxx", "u_x", "u_xx", "u_xxxx"]),
        ("burgers", sim_burg, g1d_burg, build_burgers_pool(sim_burg, g1d_burg), 1, "u", ["u*u_x", "u_xx", "u_xxx", "u_x", "u_xxxx"]),
        ("gray_scott", sim_gs, g2d_gs, build_gray_scott_pool(sim_gs, g2d_gs), 2, "v", ["lap_v", "u*v^2", "v", "u", "1"]),
        ("fitzhugh", sim_fhn, g2d_fhn, build_fitzhugh_nagumo_pool(sim_fhn, g2d_fhn), 2, "u", ["lap_u", "u", "u^3", "v", "1", "lap_v"]),
        ("navier_stokes", sim_ns, g2d_ns, build_navier_stokes_pool(sim_ns, g2d_ns), 2, "omega", ["lap_omega", "advection_omega", "1", "omega"]),
    ]

    ablations = [
        ("full_system", AcquisitionStrategy.GREEDY_DISAGREEMENT),
        ("all_active_disagreement", AcquisitionStrategy.GREEDY_DISAGREEMENT),
        ("random_acquisition", AcquisitionStrategy.RANDOM),
        ("rollout_acquisition", AcquisitionStrategy.ROLLOUT_DISAGREEMENT),
        ("single_field_validation", AcquisitionStrategy.GREEDY_DISAGREEMENT),
        ("no_bic_stopping", AcquisitionStrategy.GREEDY_DISAGREEMENT),
        ("wsindy_only", AcquisitionStrategy.GREEDY_DISAGREEMENT),
    ]

    seeds = [42, 43, 44, 45, 46]
    noise_levels = [0.0, 0.05]
    max_budget = 4

    records: List[Dict[str, Any]] = []
    ep_id = 0

    for sys_key, sim, grid, orig_pool, dim, target_chan, cand_lib in systems:
        for seed in seeds:
            for noise in noise_levels:
                # Randomized pool ordering per seed (fair non-degenerate ordering)
                rng = np.random.default_rng(seed + 1000)
                perm = rng.permutation(len(orig_pool))
                pool = [orig_pool[i] for i in perm]

                for abl_name, strat in ablations:
                    ep_id += 1
                    oracle = SimulationOracle(simulator=sim, grid=grid, max_budget=max_budget)
                    ctrl = AblatedController(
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
                        ablation_mode=abl_name,
                    )
                    if abl_name == "all_active_disagreement":
                        # Use all active hypotheses in greedy disagreement (not just top-2)
                        # Monkeypatch the select_experiment to iterate all active, not just top-2
                        ctrl.acquisition = ExperimentAcquisitionEngine(
                            strategy=strat, random_seed=seed
                        )
                    elif abl_name == "no_bic_stopping":
                        ctrl.auditor = NoStoppingAuditor()

                    ep = ctrl.run_investigation()
                    params = ep.winning_hypothesis.parameters if ep.winning_hypothesis else None
                    tier, _, max_err = evaluate_hypothesis_tier(sys_key, params)
                    records.append({
                        "episode_id": ep_id,
                        "system": sys_key,
                        "ablation": abl_name,
                        "seed": seed,
                        "noise": noise,
                        "queries_used": int(ep.total_cost.trajectory_queries),
                        "duration_s": round(ep.duration_seconds, 4),
                        "status": ep.status.value,
                        "tier": tier,
                        "tier1": 1 if tier == 1 else 0,
                        "max_param_err": round(max_err, 6) if max_err < 100.0 else -1.0,
                    })

        print(f"Completed mechanism ablations for {sys_key} ({time.time() - t_start:.1f}s)")

    if records:
        with open(out_csv, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
            writer.writeheader()
            writer.writerows(records)

    print(f"Phase 9 complete in {time.time() - t_start:.1f}s. Saved {len(records)} rows to {out_csv}")


if __name__ == "__main__":
    run_mechanism_ablations()
