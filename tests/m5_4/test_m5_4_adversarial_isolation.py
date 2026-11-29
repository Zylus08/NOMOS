"""
NOMOS Milestone M5.4 — Phase 7: Adversarial Oracle Isolation Tests
Verifies that:
  1. Learner observations have all ground-truth attributes stripped (u_clean, u_t_true, true_parameters).
  2. pde_name is replaced with deterministic SHA-256 opaque identifier independent of source pde_name.
  3. Simulator swap test: swapping hidden simulator (Burgers <-> KdV) with identical pool/controller
     produces zero leaked metadata and discovers the swapped physics purely from observations.
  4. Hard budget enforcement raises BudgetExceededError when attempting > max_budget queries.
"""

import numpy as np
import pytest

from nomos.pde.schema import Grid1D, TimeGrid
from nomos.pde.isolation import (
    create_learner_field_observation,
    DISALLOWED_EVALUATOR_ATTRIBUTES,
)
from nomos.pde.simulators.burgers import BurgersSimulator
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.closed_loop.oracle import SimulationOracle, ExperimentRequest, BudgetExceededError
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.acquisition import AcquisitionStrategy
from experiments.m5.run_m5_benchmarks import build_kdv_pool, build_burgers_pool


def test_opaque_sha256_identifier_ignores_source_pde_name():
    """Renaming raw_field.pde_name must not alter the learner-visible opaque ID or digest."""
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    t_grid = TimeGrid.create((0.0, 0.2), 15)
    sim = BurgersSimulator(nu=0.05)
    u0 = np.sin(grid.x)

    raw1 = sim.simulate(u0=u0, grid=grid, time_grid=t_grid, noise_level=0.0, random_seed=42)
    raw2 = sim.simulate(u0=u0, grid=grid, time_grid=t_grid, noise_level=0.0, random_seed=42)
    raw2.pde_name = "COMPLETELY_FAKE_SECRET_PDE_NAME"

    obs1 = create_learner_field_observation(raw1)
    obs2 = create_learner_field_observation(raw2)

    assert obs1.pde_name == obs2.pde_name
    assert obs1.pde_name.startswith("blind_system_")
    assert obs1.provenance["sha256_digest"] == obs2.provenance["sha256_digest"]

    for attr in DISALLOWED_EVALUATOR_ATTRIBUTES:
        val = getattr(obs1, attr, None)
        assert val is None, f"Disallowed attribute {attr} leaked across isolation boundary"


def test_oracle_budget_hard_rejection():
    """Oracle must strictly raise BudgetExceededError after max_budget queries."""
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim = BurgersSimulator(nu=0.05)
    oracle = SimulationOracle(simulator=sim, grid=grid, max_budget=2)

    req = ExperimentRequest(experiment_id="q1", u0=np.sin(grid.x), num_time_steps=10)
    oracle.execute_experiment(req)
    oracle.execute_experiment(req)

    with pytest.raises(BudgetExceededError):
        oracle.execute_experiment(req)


def test_adversarial_simulator_swap_no_leakage():
    """
    Swap the hidden simulator behind the oracle (KdV vs Burgers) while keeping
    candidate pool and controller configuration fixed. Verify that the controller
    only sees opaque blind_system_* IDs and changes its discovered law accordingly.
    """
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim_kdv = KdVSimulator(domain=(0.0, 2.0 * np.pi))
    sim_burg = BurgersSimulator(nu=0.1)
    pool = build_burgers_pool(sim_burg, grid)

    oracle_kdv = SimulationOracle(simulator=sim_kdv, grid=grid, max_budget=3)
    ctrl_kdv = ClosedLoopController(
        oracle=oracle_kdv,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
        max_budget=3,
        random_seed=42,
        dimension=1,
    )
    ep_kdv = ctrl_kdv.run_investigation()

    oracle_burg = SimulationOracle(simulator=sim_burg, grid=grid, max_budget=3)
    ctrl_burg = ClosedLoopController(
        oracle=oracle_burg,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=AcquisitionStrategy.GREEDY_DISAGREEMENT,
        max_budget=3,
        random_seed=42,
        dimension=1,
    )
    ep_burg = ctrl_burg.run_investigation()

    # Both episodes must report blind opaque system names, never true simulator names
    assert ep_kdv.system_name.startswith("blind_system_")
    assert ep_burg.system_name.startswith("blind_system_")
    assert ep_kdv.system_name != ep_burg.system_name

    # Discovered equations must differ (KdV should involve u_xxx, Burgers should involve u_xx)
    assert ep_kdv.winning_hypothesis is not None
    assert ep_burg.winning_hypothesis is not None
    assert "u_xxx" in ep_kdv.winning_hypothesis.parameters
    assert "u_xx" in ep_burg.winning_hypothesis.parameters
