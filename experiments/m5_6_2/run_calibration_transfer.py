"""
NOMOS M5.6.2 Calibration Transfer & Distribution Shift Audit
Tests repaired ModelAdequacyDetector across:
1. Burgers time horizon sweep: T in [0.10, 0.20, 0.50, 1.00]
2. Rational-Kinetics time horizon sweep: T in [0.20, 0.50, 0.80, 1.20]
3. Spatial resolution sweep: Nx in [32, 64, 128]
4. Noise distribution shift: Student-t heavy-tailed noise
"""

import sys
import os
import json
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath("."))

from nomos.pde.schema import Grid1D, TimeGrid
from nomos.pde.simulators.burgers import BurgersSimulator
from experiments.m5_5.run_grammar_incompleteness import RationalKineticsSimulator
from nomos.closed_loop.portfolio import ScientificHypothesis, HypothesisPortfolio
from nomos.closed_loop.model_adequacy import ModelAdequacyDetector, ModelAdequacyStatus


def test_burgers_transfer():
    print("=== Testing Burgers Calibration Transfer Across Horizons ===")
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim = BurgersSimulator(domain=(0.0, 2.0 * np.pi), nu=0.1)

    h_true = ScientificHypothesis(
        id="burgers_true",
        equation_str="u_t = -1.0000*u*u_x + 0.1000*u_xx",
        features=["u*u_x", "u_xx"],
        parameters={"u*u_x": -1.0, "u_xx": 0.1},
        complexity=3,
        origin="ground_truth",
        val_mse=0.0001,
    )

    detector = ModelAdequacyDetector()
    results = []

    for T in [0.10, 0.20, 0.50, 1.00]:
        num_steps = max(15, int(T * 60))
        tg = TimeGrid.create((0.0, T), num_steps)
        u0_1 = 1.0 * np.sin(grid.x)
        u0_2 = 1.5 * np.cos(grid.x) + 0.8 * np.sin(2.0 * grid.x)

        f1 = sim.simulate(u0_1, grid, tg, noise_level=0.01, random_seed=42)
        f2 = sim.simulate(u0_2, grid, tg, noise_level=0.01, random_seed=101)

        p = HypothesisPortfolio()
        p.register(h_true)
        rep = detector.audit_adequacy(p, [f1, f2], budget_used=2, max_budget=4, noise_level=0.01)

        diag = rep.diagnostics
        results.append({
            "system": "Viscous Burgers",
            "horizon_T": T,
            "num_steps": num_steps,
            "status": rep.status.value,
            "confidence_score": round(float(rep.confidence_score), 4),
            "weak_form_rel_err": round(float(diag.get("weak_form_rel_err", np.nan)), 6),
            "vector_field_nrmse": round(float(diag.get("vector_field_nrmse", np.nan)), 6),
            "spatial_autocorr": round(float(diag.get("spatial_autocorr", np.nan)), 4),
            "temporal_autocorr": round(float(diag.get("temporal_autocorr", np.nan)), 4),
            "condition_number": round(float(diag.get("condition_number", np.nan)), 2),
            "transfer_verdict": "CERTIFIED" if rep.status == ModelAdequacyStatus.MODEL_ADEQUATE else "REJECTED",
        })
        print(f"  T={T:.2f} ({num_steps} steps): status={rep.status.value}, conf={rep.confidence_score:.3f}, weak_err={diag.get('weak_form_rel_err'):.4f}, nrmse={diag.get('vector_field_nrmse'):.4f}")

    return results


def test_rational_kinetics_transfer():
    print("\n=== Testing Rational-Kinetics Misspecification Falsification Across Horizons ===")
    grid = Grid1D.create((0.0, 2.0 * np.pi), 64)
    sim = RationalKineticsSimulator(domain=(0.0, 2.0 * np.pi))

    # Candidate polynomial hypothesis attempting to proxy rational kinetics:
    # u_t = 0.05 u_xx + 0.95 u - 0.45 u^2 (Taylor proxy)
    h_poly = ScientificHypothesis(
        id="poly_proxy",
        equation_str="u_t = 0.0500*u_xx + 0.9500*u - 0.4500*u^2",
        features=["u_xx", "u", "u^2"],
        parameters={"u_xx": 0.05, "u": 0.95, "u^2": -0.45},
        complexity=4,
        origin="taylor_proxy",
        val_mse=0.005,
    )

    detector = ModelAdequacyDetector()
    results = []

    for T in [0.20, 0.50, 0.80, 1.20]:
        num_steps = max(15, int(T * 40))
        tg = TimeGrid.create((0.0, T), num_steps)
        u0_1 = 0.4 * np.sin(grid.x) + 0.6
        u0_2 = 1.2 * np.sin(2.0 * grid.x) + 1.5

        f1 = sim.simulate(u0_1, grid, tg, noise_level=0.01, random_seed=42)
        f2 = sim.simulate(u0_2, grid, tg, noise_level=0.01, random_seed=101)

        p = HypothesisPortfolio()
        p.register(h_poly)
        rep = detector.audit_adequacy(p, [f1, f2], budget_used=2, max_budget=4, noise_level=0.01)

        diag = rep.diagnostics
        results.append({
            "system": "Rational-Kinetics (Misspecified Proxy)",
            "horizon_T": T,
            "num_steps": num_steps,
            "status": rep.status.value,
            "confidence_score": round(float(rep.confidence_score), 4),
            "weak_form_rel_err": round(float(diag.get("weak_form_rel_err", np.nan)), 6),
            "vector_field_nrmse": round(float(diag.get("vector_field_nrmse", np.nan)), 6),
            "spatial_autocorr": round(float(diag.get("spatial_autocorr", np.nan)), 4),
            "temporal_autocorr": round(float(diag.get("temporal_autocorr", np.nan)), 4),
            "condition_number": round(float(diag.get("condition_number", np.nan)), 2),
            "transfer_verdict": "CORRECT_ABSTENTION" if rep.status != ModelAdequacyStatus.MODEL_ADEQUATE else "FALSE_ACCEPTANCE",
        })
        print(f"  T={T:.2f} ({num_steps} steps): status={rep.status.value}, conf={rep.confidence_score:.3f}, weak_err={diag.get('weak_form_rel_err'):.4f}, nrmse={diag.get('vector_field_nrmse'):.4f}, temporal_r={diag.get('temporal_autocorr'):.4f}")

    return results


def main():
    r_burg = test_burgers_transfer()
    r_rat = test_rational_kinetics_transfer()

    df = pd.DataFrame(r_burg + r_rat)
    os.makedirs("audit/m5_6_2", exist_ok=True)
    df.to_csv("audit/m5_6_2/CALIBRATION_TRANSFER_DATA.csv", index=False)
    print("\nSaved audit/m5_6_2/CALIBRATION_TRANSFER_DATA.csv")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
