"""
Trust OS Rationale Generator

Generates human-readable explanations for governance decisions.
Every decision — including HOLD — must be justified and logged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.decision_engine import (
        Decision,
        DeliberationState,
        SignalInputs,
    )


def generate_rationale(
    decision: Decision,
    inputs: SignalInputs,
    deliberation: DeliberationState,
    confidence_required: float = 0.75,
) -> str:
    """Generate a short rationale explaining the governance decision.

    Args:
        decision: The governance decision made.
        inputs: Signal inputs for evaluation.
        deliberation: The deliberation state.
        confidence_required: Minimum confidence to justify ACT.
            Passed from policy profiles to ensure rationale accuracy.
    """
    from core.decision_engine import Decision

    if decision == Decision.HOLD:
        return _hold_rationale(inputs, deliberation, confidence_required)
    elif decision == Decision.ACT:
        return _act_rationale(inputs, deliberation)
    elif decision == Decision.ESCALATE:
        return _escalate_rationale(inputs, deliberation)
    return "Decision rationale unavailable."


def _hold_rationale(
    inputs: SignalInputs,
    deliberation: DeliberationState,
    confidence_required: float = 0.75,
) -> str:
    reasons = []

    if inputs.risk_score < inputs.policy_threshold:
        reasons.append(
            f"Risk ({inputs.risk_score:.0f}) is below policy threshold ({inputs.policy_threshold:.0f})."
        )

    if inputs.confidence_score < confidence_required:
        reasons.append(
            f"Confidence ({inputs.confidence_score:.2f}) is insufficient for justified intervention "
            f"(required: {confidence_required:.2f})."
        )

    if inputs.volatility >= 70:
        reasons.append(
            f"High volatility ({inputs.volatility:.0f}) suggests continued observation."
        )

    if not reasons:
        reasons.append("Conditions do not meet criteria for intervention.")

    reasons.append("Waiting is currently the more accountable state.")
    return " ".join(reasons)


def _act_rationale(inputs: SignalInputs, deliberation: DeliberationState) -> str:
    reasons = [
        f"Risk ({inputs.risk_score:.0f}) exceeds policy threshold ({inputs.policy_threshold:.0f}).",
        f"Confidence ({inputs.confidence_score:.2f}) is sufficient for intervention.",
        f"Volatility ({inputs.volatility:.0f}) is within acceptable range for action.",
    ]
    return " ".join(reasons)


def _escalate_rationale(inputs: SignalInputs, deliberation: DeliberationState) -> str:
    reasons = []

    if inputs.risk_score >= inputs.escalation_threshold:
        reasons.append(
            f"Risk ({inputs.risk_score:.0f}) exceeds escalation threshold ({inputs.escalation_threshold:.0f})."
        )

    if inputs.risk_score > 90:
        reasons.append(
            f"Risk ({inputs.risk_score:.0f}) is critically elevated (>90)."
        )

    if inputs.risk_score > 75 and inputs.volatility > 80:
        reasons.append(
            f"High risk ({inputs.risk_score:.0f}) combined with extreme volatility ({inputs.volatility:.0f})."
        )

    reasons.append("Conditions require human review or higher-order governance.")
    return " ".join(reasons)
