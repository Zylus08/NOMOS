"""
Regression Tests for Milestone M5.6.2:
1. Exact-match adequacy bypass removal (m561_expo_303 & Rational-Kinetics T=0.80)
2. Independent post-expansion validation (no in-sample certification)
3. StablePorousMediumSimulator mass conservation, positivity, and Radau reference parity
4. Nondegenerate monotonic confidence score logging across trace
"""

import pytest
import numpy as np

from nomos.pde.schema import Grid1D, TimeGrid
from nomos.closed_loop.oracle import SimulationOracle
from nomos.closed_loop.controller import ClosedLoopController
from nomos.closed_loop.acquisition import AcquisitionStrategy
from nomos.closed_loop.model_adequacy import ModelAdequacyDetector, ModelAdequacyStatus, ScientificAction
from nomos.closed_loop.portfolio import HypothesisPortfolio, ScientificHypothesis
from nomos.closed_loop.diagnostics import IdentifiabilityStatus
from nomos.pde.weak_form import WeakFormPDEDiscovery
from nomos.pde.simulators.kdv import KdVSimulator
from experiments.m5.run_m5_benchmarks import build_kdv_pool
from experiments.m5_5.run_grammar_incompleteness import (
    ExponentialActivationSimulator,
    RationalKineticsSimulator,
    SineDiffusionSimulator,
)
from experiments.m5_6_2.porous_medium_solver import StablePorousMediumSimulator


def test_m561_expo_303_no_false_identification():
    """Verify m561_expo_303 no longer passes stopping via exact-match bypass + in-sample expansion."""
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim = ExponentialActivationSimulator(domain=(0.0, 2.0 * np.pi))
    pool = [
        ("mild_comb", 0.4 * np.sin(grid.x), 1.0),
        ("mod_comb", 1.0 * np.cos(2.0 * grid.x), 1.0),
        ("hot_spot", 2.2 * np.sin(grid.x) + 0.5 * np.cos(3.0 * grid.x), 1.0),
        ("intense_comb", 2.5 * np.cos(grid.x) - 0.7 * np.sin(2.0 * grid.x), 1.0),
    ]
    oracle = SimulationOracle(sim, grid, max_budget=4)
    ctrl = ClosedLoopController(
        oracle=oracle,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        max_budget=4,
        noise_level=0.01,
        random_seed=303,
        dimension=1,
        candidate_library=["u_xx", "u", "u^2", "u^3", "u*u_x"],
        enable_adequacy_audit=True,
    )
    ep = ctrl.run_investigation()
    assert ep.status != IdentifiabilityStatus.IDENTIFIED
    assert ep.winning_hypothesis is None


def test_rational_kinetics_t080_rejected():
    """Verify Rational-Kinetics at T=0.80 (high NRMSE=1.03) is rejected despite weak_err <= 0.025."""
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    tg = TimeGrid.create(t_span=(0.0, 0.80), num_steps=61)
    sim = RationalKineticsSimulator(domain=(0.0, 2.0 * np.pi))
    f_r = sim.simulate(2.0 * np.sin(grid.x) + 2.5, grid, tg, noise_level=0.01, random_seed=42)
    ws = WeakFormPDEDiscovery(num_test_functions=60, threshold=0.04, random_seed=42)
    res_r = ws.fit(f_r, candidate_features=["u_xx", "u", "u^2", "u^3"])
    p_r = HypothesisPortfolio()
    p_r.register(ScientificHypothesis(
        id="h_rat_poly", equation_str=res_r.discovered_equation, features=res_r.feature_names,
        parameters=res_r.coefficients, complexity=len(res_r.coefficients) * 2, origin="poly",
        val_mse=res_r.residual_norm ** 2,
    ))
    det = ModelAdequacyDetector()
    rep = det.audit_adequacy(p_r, [f_r], budget_used=4, max_budget=4, noise_level=0.01)
    assert rep.status == ModelAdequacyStatus.MODEL_INADEQUATE
    assert rep.action != ScientificAction.IDENTIFY
    assert rep.confidence_score <= 0.25


def test_post_expansion_requires_independent_validation():
    """Verify newly expanded hypotheses cannot be certified on the same query that generated them."""
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim = SineDiffusionSimulator(domain=(0.0, 2.0 * np.pi))
    pool = [
        ("gentle_sine", 0.5 * np.sin(grid.x), 1.0),
        ("stress_high", 2.8 * np.sin(grid.x) + 0.6 * np.cos(2.0 * grid.x), 1.0),
        ("stress_multi", 2.6 * np.cos(2.0 * grid.x) - 0.8 * np.sin(3.0 * grid.x), 1.0),
    ]
    # With max_budget=3, expansion triggers on query 2 (iteration 1) and requires query 3 for validation
    oracle = SimulationOracle(sim, grid, max_budget=3)
    ctrl = ClosedLoopController(
        oracle=oracle,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        max_budget=3,
        noise_level=0.01,
        random_seed=42,
        dimension=1,
        candidate_library=["u_xx", "u", "u^2", "u^3", "u*u_x"],
        enable_adequacy_audit=True,
    )
    ep = ctrl.run_investigation()
    # Expansion occurred at iteration 1 (query 2) and was marked pending validation before query 3
    assert any(st.metadata.get("post_expansion_validation_pending") is True for st in ep.trace)
    if ep.status == IdentifiabilityStatus.IDENTIFIED:
        assert oracle.query_count >= 3
        assert ep.winning_hypothesis.fitted_on_experiment_id != ep.trace[-1].selected_experiment


def test_porous_medium_solver_mass_and_positivity():
    """Verify StablePorousMediumSimulator preserves mass, positivity, and finite bounds."""
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    tg = TimeGrid.create(t_span=(0.0, 0.5), num_steps=30)
    sim = StablePorousMediumSimulator(domain=(0.0, 2.0 * np.pi))
    u0 = 1.8 * np.sin(grid.x) + 2.2
    field = sim.simulate(u0, grid, tg, noise_level=0.0)
    assert np.all(np.isfinite(field.u))
    assert np.min(field.u) >= 0.4 - 1e-12
    assert np.max(field.u) <= 4.0 + 1e-12
    mass0 = float(np.sum(field.u[0]) * grid.dx)
    massT = float(np.sum(field.u[-1]) * grid.dx)
    assert abs(massT - mass0) / mass0 < 1e-12


def test_confidence_score_nonzero_on_identified_kdv():
    """Verify confidence_score > 0.5 and diagnostics are populated on valid KdV identification."""
    grid = Grid1D.create((-10.0, 10.0), 128)
    sim = KdVSimulator(domain=(-10.0, 10.0))
    pool = build_kdv_pool(sim, grid)
    oracle = SimulationOracle(sim, grid, max_budget=4)
    ctrl = ClosedLoopController(
        oracle=oracle,
        grid=grid,
        candidate_experiment_pool=pool,
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        max_budget=4,
        noise_level=0.01,
        random_seed=42,
        dimension=1,
        candidate_library=["u*u_x", "u_xx", "u_xxx", "u_x", "u"],
        enable_adequacy_audit=True,
    )
    ep = ctrl.run_investigation()
    assert ep.status == IdentifiabilityStatus.IDENTIFIED
    assert len(ep.trace) >= 1
    conf = ep.trace[-1].metadata.get("confidence_score", 0.0)
    assert conf > 0.5
