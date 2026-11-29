"""
Unit and Integration Tests for Milestone M5.5:
Scientific Self-Doubt, Model Inadequacy Detection & Epistemic Falsification
"""

import pytest
import numpy as np

from nomos.pde.schema import Grid1D, TimeGrid, SpatiotemporalField, BoundaryConditionType
from nomos.closed_loop.portfolio import ScientificHypothesis, HypothesisPortfolio
from nomos.closed_loop.model_adequacy import (
    ModelAdequacyDetector,
    ModelAdequacyStatus,
    ScientificAction,
)
from nomos.closed_loop.acquisition import ExperimentAcquisitionEngine, AcquisitionStrategy
from nomos.pde.simulators.kdv import KdVSimulator
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5_5.run_grammar_incompleteness import SineDiffusionSimulator
from experiments.m5_5.run_missing_state_experiments import CoupledFitzHughNagumo1DSimulator


def test_kdv_positive_control_adequate():
    """Verify that the true KdV law passes epistemic adequacy testing on rich data."""
    grid = Grid1D.create((-10.0, 10.0), 128)
    sim = KdVSimulator(domain=(-10.0, 10.0))
    tg = TimeGrid.create(t_span=(0.0, 0.2), num_steps=31)

    # Multi-soliton field (non-collinear)
    u0_1 = 6.0 / (np.cosh(grid.x + 3.0)**2) + 3.0 / (np.cosh(np.sqrt(0.5)*(grid.x - 3.0))**2)
    u0_2 = 8.0 / (np.cosh(grid.x)**2)

    f1 = sim.simulate(u0_2, grid, tg, noise_level=0.0)
    f2 = sim.simulate(u0_1, grid, tg, noise_level=0.0)

    h_true = ScientificHypothesis(
        id="kdv_true",
        equation_str="u_t = -6.0000*u*u_x - 1.0000*u_xxx",
        features=["u*u_x", "u_xxx"],
        parameters={"u*u_x": -6.0, "u_xxx": -1.0},
        complexity=4,
        origin="ground_truth",
        val_mse=0.001,
    )

    portfolio = HypothesisPortfolio()
    portfolio.register(h_true)

    detector = ModelAdequacyDetector()
    report = detector.audit_adequacy(portfolio, [f1, f2], budget_used=2, max_budget=4, noise_level=0.0)

    assert report.status == ModelAdequacyStatus.MODEL_ADEQUATE
    assert report.action == ScientificAction.IDENTIFY
    assert report.winning_hypothesis is not None
    assert report.diagnostics["weak_form_rel_err"] < 0.035
    assert report.diagnostics["condition_number"] < 500.0


def test_collinear_terms_rejected():
    """Verify that candidate models with degenerate condition numbers (kappa > 500) are rejected."""
    grid = Grid1D.create((-10.0, 10.0), 128)
    sim = KdVSimulator(domain=(-10.0, 10.0))
    tg = TimeGrid.create(t_span=(0.0, 0.1), num_steps=21)

    # Single soliton where u_t = -4c u_x makes u*u_x and u_x collinear
    u0 = 6.0 / (np.cosh(grid.x)**2)
    f1 = sim.simulate(u0, grid, tg, noise_level=0.0)

    # Collinear hypothesis containing both u*u_x and u_x
    h_collinear = ScientificHypothesis(
        id="collinear_hyp",
        equation_str="u_t = -1.0*u*u_x - 2.0*u_x",
        features=["u*u_x", "u_x"],
        parameters={"u*u_x": -1.0, "u_x": -2.0},
        complexity=4,
        origin="degenerate_proposal",
        val_mse=0.5,
    )

    portfolio = HypothesisPortfolio()
    portfolio.register(h_collinear)

    detector = ModelAdequacyDetector(max_condition_number=200.0)
    report = detector.audit_adequacy(portfolio, [f1], budget_used=1, max_budget=4, noise_level=0.0)

    # Must reject and refuse identification
    assert report.status in (
        ModelAdequacyStatus.INSUFFICIENT_EXCITATION,
        ModelAdequacyStatus.MULTIPLE_ADEQUATE_MODELS,
        ModelAdequacyStatus.MODEL_INADEQUATE,
        ModelAdequacyStatus.MISSING_STATE_SUSPECTED,
    )
    assert report.winning_hypothesis is None


def test_grammar_misspecification_rejected():
    """Verify that polynomial approximations to Sine-Diffusion are rejected as MODEL_INADEQUATE."""
    grid = Grid1D.create((-np.pi, np.pi), 64)
    sim = SineDiffusionSimulator(domain=(-np.pi, np.pi))
    tg = TimeGrid.create(t_span=(0.0, 0.1), num_steps=21)

    # High-amplitude wave exposes Taylor truncation
    u0 = 2.5 * np.sin(grid.x)
    f1 = sim.simulate(u0, grid, tg, noise_level=0.01, random_seed=42)

    # Best cubic Taylor polynomial approximation
    h_poly = ScientificHypothesis(
        id="poly_sine_approx",
        equation_str="u_t = +0.1*u_xx - 1.0*u + 0.1667*u^3",
        features=["u_xx", "u", "u^3"],
        parameters={"u_xx": 0.1, "u": -1.0, "u^3": 0.1667},
        complexity=6,
        origin="polynomial_taylor",
        val_mse=0.2,
    )

    portfolio = HypothesisPortfolio()
    portfolio.register(h_poly)

    detector = ModelAdequacyDetector()
    report = detector.audit_adequacy(portfolio, [f1], budget_used=1, max_budget=4, noise_level=0.01)

    assert report.status in (ModelAdequacyStatus.MODEL_INADEQUATE, ModelAdequacyStatus.INSUFFICIENT_EXCITATION)
    assert report.winning_hypothesis is None


def test_missing_state_memory_rejected():
    """Verify that unobserved latent states trigger temporal autocorrelation rejection."""
    grid = Grid1D.create((0.0, 2 * np.pi), 64)
    sim = CoupledFitzHughNagumo1DSimulator(omit_v=True)
    tg = TimeGrid.create(t_span=(0.0, 0.2), num_steps=41)

    u0 = np.sin(grid.x)
    f1 = sim.simulate(u0, grid, tg, noise_level=0.005, random_seed=42)

    # Candidate single-state cubic model
    h_single = ScientificHypothesis(
        id="fhn_single_u",
        equation_str="u_t = +0.1*u_xx + 1.0*u - 1.0*u^3",
        features=["u_xx", "u", "u^3"],
        parameters={"u_xx": 0.1, "u": 1.0, "u^3": -1.0},
        complexity=6,
        origin="markovian_projection",
    )

    portfolio = HypothesisPortfolio()
    portfolio.register(h_single)

    detector = ModelAdequacyDetector()
    report = detector.audit_adequacy(portfolio, [f1], budget_used=1, max_budget=4, noise_level=0.005)

    assert report.status in (ModelAdequacyStatus.MISSING_STATE_SUSPECTED, ModelAdequacyStatus.MODEL_INADEQUATE)
    assert report.winning_hypothesis is None


def test_active_criticism_acquisition_prioritizes_stress():
    """Verify that ACTIVE_MODEL_CRITICISM prioritizes high amplitude / curvature candidates."""
    grid = Grid1D.create((-np.pi, np.pi), 64)

    h1 = ScientificHypothesis(
        id="h1", equation_str="u_t = 0.1*u_xx", features=["u_xx"], parameters={"u_xx": 0.1}, complexity=2, origin="a"
    )
    h2 = ScientificHypothesis(
        id="h2", equation_str="u_t = 0.1*u_xx - 1.0*u", features=["u_xx", "u"], parameters={"u_xx": 0.1, "u": -1.0}, complexity=4, origin="b"
    )
    portfolio = HypothesisPortfolio()
    portfolio.register(h1)
    portfolio.register(h2)

    pool = [
        ("gentle_wave", 0.5 * np.sin(grid.x), 0.1),
        ("stress_wave", 2.8 * np.sin(2 * grid.x), 0.1),
    ]

    engine = ExperimentAcquisitionEngine(
        strategy=AcquisitionStrategy.ACTIVE_MODEL_CRITICISM,
        lambda_falsify=1.0,
    )

    chosen_lbl, _, score, scores = engine.select_experiment(
        portfolio=portfolio,
        candidate_pool=pool,
        dx=grid.dx,
        periodic=True,
    )

    assert chosen_lbl == "stress_wave"
    assert scores["stress_wave"] > scores["gentle_wave"]
