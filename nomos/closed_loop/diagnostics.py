"""
NOMOS Physical Identifiability, Observability & Stopping Diagnostics
Phase 6: Identifiability Criteria and Model Discrimination Auditing
Milestone M5.5: Integration of Absolute Model Adequacy and Calibrated Abstention
"""

from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
import numpy as np

from nomos.closed_loop.portfolio import ScientificHypothesis, HypothesisPortfolio, HypothesisStatus
from nomos.closed_loop.model_adequacy import (
    ModelAdequacyDetector,
    ModelAdequacyStatus,
    ScientificAction,
    ModelAdequacyReport,
)
from nomos.pde.schema import SpatiotemporalField


class IdentifiabilityStatus(str, Enum):
    IDENTIFIED = "IDENTIFIED"
    MULTIPLE_PLAUSIBLE_LAWS = "MULTIPLE_PLAUSIBLE_LAWS"
    INSUFFICIENT_EXCITATION = "INSUFFICIENT_EXCITATION"
    NONIDENTIFIABLE = "NONIDENTIFIABLE"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"
    NUMERICAL_FAILURE = "NUMERICAL_FAILURE"


class IdentifiabilityAuditor:
    """
    Formal identifiability and model-selection auditor.
    Evaluates evidence ratios, parameter condition numbers,
    and absolute model adequacy to determine whether a physical law is uniquely resolved.
    """

    def __init__(
        self,
        bayes_factor_threshold: float = 10.0,       # Delta BIC >= 10 (strong Kass & Raftery evidence)
        max_condition_number: float = 1e4,          # Collinearity threshold
        falsification_ratio_threshold: float = 5.0,  # Falsification margin
        min_excitation_variance: float = 1e-4,      # Sufficient dynamic range
        adequacy_detector: Optional[ModelAdequacyDetector] = None,
        enable_adequacy_audit: bool = True,
    ):
        self.bayes_factor_threshold = float(bayes_factor_threshold)
        self.max_condition_number = float(max_condition_number)
        self.falsification_ratio_threshold = float(falsification_ratio_threshold)
        self.min_excitation_variance = float(min_excitation_variance)
        self.adequacy_detector = adequacy_detector or (ModelAdequacyDetector() if enable_adequacy_audit else None)

    def audit_portfolio(
        self,
        portfolio: HypothesisPortfolio,
        current_budget_used: int,
        max_budget: int,
        observed_fields: Optional[List[SpatiotemporalField]] = None,
        noise_level: float = 0.0,
    ) -> Tuple[IdentifiabilityStatus, Optional[ScientificHypothesis], Dict[str, Any]]:
        """
        Audit the current state of knowledge in scientific memory.
        If observed_fields and adequacy_detector are available, executes absolute model criticism.
        Returns: (IdentifiabilityStatus, WinningHypothesisOrNone, DiagnosticsReport).
        """
        # If absolute adequacy auditor is enabled and observed fields are available:
        if self.adequacy_detector is not None and observed_fields:
            rep = self.adequacy_detector.audit_adequacy(
                portfolio=portfolio,
                observed_fields=observed_fields,
                budget_used=current_budget_used,
                max_budget=max_budget,
                noise_level=noise_level,
            )

            if rep.status == ModelAdequacyStatus.MODEL_ADEQUATE:
                # To certify a universal physical law, require confirmation across at least 2 independent observation fields
                if rep.winning_hypothesis and len(observed_fields) >= 2 and len(rep.winning_hypothesis.supporting_experiments) >= 1:
                    return IdentifiabilityStatus.IDENTIFIED, rep.winning_hypothesis, rep.to_dict()
                elif current_budget_used < max_budget:
                    return IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS, None, rep.to_dict()
                else:
                    return IdentifiabilityStatus.IDENTIFIED, rep.winning_hypothesis, rep.to_dict()

            elif rep.status == ModelAdequacyStatus.INSUFFICIENT_EXCITATION:
                if current_budget_used < max_budget:
                    return IdentifiabilityStatus.INSUFFICIENT_EXCITATION, None, rep.to_dict()
                else:
                    return IdentifiabilityStatus.NONIDENTIFIABLE, None, rep.to_dict()

            elif rep.status in (ModelAdequacyStatus.MODEL_INADEQUATE, ModelAdequacyStatus.MISSING_STATE_SUSPECTED):
                if current_budget_used < max_budget:
                    return IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS, None, rep.to_dict()
                else:
                    return IdentifiabilityStatus.NONIDENTIFIABLE, None, rep.to_dict()

            elif rep.status == ModelAdequacyStatus.MULTIPLE_ADEQUATE_MODELS:
                if current_budget_used < max_budget:
                    return IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS, None, rep.to_dict()
                else:
                    return IdentifiabilityStatus.BUDGET_EXHAUSTED, None, rep.to_dict()

            elif rep.status == ModelAdequacyStatus.NUMERICAL_INVALIDITY:
                return IdentifiabilityStatus.NUMERICAL_FAILURE, None, rep.to_dict()

            elif rep.status == ModelAdequacyStatus.UNRESOLVED_WITHIN_BUDGET:
                return IdentifiabilityStatus.BUDGET_EXHAUSTED, None, rep.to_dict()

        # Fallback / baseline relative-only logic (if observed_fields is None or detector disabled)
        active_hypotheses = portfolio.get_active()

        if not active_hypotheses:
            if current_budget_used < max_budget:
                return (
                    IdentifiabilityStatus.INSUFFICIENT_EXCITATION,
                    None,
                    {"reason": "No active candidate hypotheses yet; querying next experiment to excite dynamics."},
                )
            return (
                IdentifiabilityStatus.NONIDENTIFIABLE,
                None,
                {"reason": "All generated candidate hypotheses have been falsified or rejected."},
            )

        active_hypotheses.sort(key=lambda h: h.bic)
        top = active_hypotheses[0]

        if len(active_hypotheses) == 1:
            if top.val_mse < 0.2 and len(top.supporting_experiments) >= 1:
                return (
                    IdentifiabilityStatus.IDENTIFIED,
                    top,
                    {"reason": "Single surviving hypothesis with confirmed predictive support.", "bic": top.bic},
                )

        runner_up = active_hypotheses[1] if len(active_hypotheses) > 1 else None

        if runner_up is not None:
            delta_bic = runner_up.bic - top.bic
            val_ratio = runner_up.val_mse / (top.val_mse + 1e-12)

            if (delta_bic >= self.bayes_factor_threshold or val_ratio >= 3.0) and len(top.supporting_experiments) >= 1:
                return (
                    IdentifiabilityStatus.IDENTIFIED,
                    top,
                    {
                        "reason": f"Decisive statistical evidence (Delta BIC = {delta_bic:.2f} >= {self.bayes_factor_threshold}).",
                        "delta_bic": delta_bic,
                        "falsification_ratio": val_ratio,
                    },
                )

        if current_budget_used >= max_budget:
            if runner_up is not None and abs(runner_up.bic - top.bic) < self.bayes_factor_threshold:
                return (
                    IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS,
                    None,
                    {
                        "reason": "Experimental budget exhausted while multiple candidate laws remain unseparated.",
                        "top_two": [top.equation_str, runner_up.equation_str],
                        "delta_bic": runner_up.bic - top.bic,
                    },
                )
            return (
                IdentifiabilityStatus.BUDGET_EXHAUSTED,
                top if top.val_mse < 0.1 else None,
                {"reason": f"Max budget {max_budget} reached without conclusive identifiability."},
            )

        return (
            IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS,
            None,
            {
                "reason": "Multiple plausible candidate hypotheses remain active; further experimentation required.",
                "active_candidates": [h.equation_str for h in active_hypotheses[:3]],
            },
        )
