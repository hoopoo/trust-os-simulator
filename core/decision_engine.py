"""
Trust OS Decision Engine

Core governance kernel that determines whether to HOLD, ACT, or ESCALATE
based on signal inputs, uncertainty, volatility, confidence, and policy thresholds.

HOLD is a first-class governed state, not a fallback.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Tuple


class Decision(Enum):
    HOLD = "HOLD"
    ACT = "ACT"
    ESCALATE = "ESCALATE"


class ObservationState(Enum):
    STABLE = "Stable"
    WATCH = "Watch"
    UNCERTAIN = "Uncertain"
    CRITICAL = "Critical"


class LedgerType(Enum):
    NON_ACTION = "NON-ACTION"
    ACTION = "ACTION"
    ESCALATION = "ESCALATION"


@dataclass
class SignalInputs:
    signal_strength: float  # 0-100
    risk_score: float  # 0-100
    confidence_score: float  # 0.0-1.0
    volatility: float  # 0-100
    policy_threshold: float  # 0-100
    escalation_threshold: float  # 0-100


@dataclass
class DeliberationState:
    observation_state: ObservationState
    consensus_score: float
    policy_validated: bool
    monitoring_recommendation: str


@dataclass
class DecisionResult:
    decision: Decision
    rationale: str
    ledger_type: LedgerType
    deliberation: DeliberationState


def compute_consensus_score(inputs: SignalInputs) -> float:
    """
    Compute consensus score from inputs.
    Formula: (risk_score * 0.5) + (confidence_score * 100 * 0.3) - (volatility * 0.2)
    Clamped to 0-100.
    """
    score = (
        (inputs.risk_score * 0.5)
        + (inputs.confidence_score * 100 * 0.3)
        - (inputs.volatility * 0.2)
    )
    return max(0.0, min(100.0, score))


def classify_observation_state(inputs: SignalInputs) -> ObservationState:
    """
    Classify the observation state based on risk, volatility, and confidence.

    Rules (evaluated in priority order):
    - Critical: risk > 80
    - Uncertain: confidence < 0.6 or volatility > 60
    - Watch: risk between 30 and 60
    - Stable: risk < 30 and volatility < 30
    """
    if inputs.risk_score > 80:
        return ObservationState.CRITICAL
    if inputs.confidence_score < 0.6 or inputs.volatility > 60:
        return ObservationState.UNCERTAIN
    if 30 <= inputs.risk_score <= 60:
        return ObservationState.WATCH
    if inputs.risk_score < 30 and inputs.volatility < 30:
        return ObservationState.STABLE
    # Fallback for edge cases (e.g., risk 60-80, confidence >= 0.6, volatility <= 60)
    return ObservationState.WATCH


def get_monitoring_recommendation(obs_state: ObservationState) -> str:
    """Return monitoring recommendation based on observation state."""
    recommendations = {
        ObservationState.STABLE: "No immediate monitoring required. Continue periodic observation.",
        ObservationState.WATCH: "Increased monitoring recommended. Review at next evaluation cycle.",
        ObservationState.UNCERTAIN: "Active monitoring required. Reduce evaluation interval.",
        ObservationState.CRITICAL: "Continuous monitoring engaged. Immediate review required.",
    }
    return recommendations[obs_state]


def evaluate(inputs: SignalInputs, confidence_required: float = 0.75) -> DecisionResult:
    """
    Core governance evaluation.

    Decision priority:
    1. ESCALATE - if risk exceeds escalation threshold, or extreme conditions
    2. ACT - if risk exceeds policy threshold with sufficient confidence and stability
    3. HOLD - the governed default state

    Args:
        inputs: Signal inputs for evaluation.
        confidence_required: Minimum confidence to justify ACT (default 0.75).
            Overridden by policy profiles (Conservative=0.85, Aggressive=0.60).

    Observation precedes action. Deliberation precedes intervention.
    HOLD is a governed state, not a fallback.
    """
    from core.rationale import generate_rationale

    # Phase 1: Observation
    consensus_score = compute_consensus_score(inputs)
    observation_state = classify_observation_state(inputs)
    monitoring_rec = get_monitoring_recommendation(observation_state)

    # Phase 2: Policy validation
    policy_validated = inputs.risk_score >= inputs.policy_threshold

    deliberation = DeliberationState(
        observation_state=observation_state,
        consensus_score=round(consensus_score, 2),
        policy_validated=policy_validated,
        monitoring_recommendation=monitoring_rec,
    )

    # Phase 3: Decision rules (order matters)

    # ESCALATE conditions
    if (
        inputs.risk_score >= inputs.escalation_threshold
        or inputs.risk_score > 90
        or (inputs.risk_score > 75 and inputs.volatility > 80)
    ):
        decision = Decision.ESCALATE
        rationale = generate_rationale(decision, inputs, deliberation, confidence_required)
        return DecisionResult(
            decision=decision,
            rationale=rationale,
            ledger_type=LedgerType.ESCALATION,
            deliberation=deliberation,
        )

    # ACT conditions
    if (
        inputs.risk_score >= inputs.policy_threshold
        and inputs.confidence_score >= confidence_required
        and inputs.volatility < 70
    ):
        decision = Decision.ACT
        rationale = generate_rationale(decision, inputs, deliberation, confidence_required)
        return DecisionResult(
            decision=decision,
            rationale=rationale,
            ledger_type=LedgerType.ACTION,
            deliberation=deliberation,
        )

    # HOLD - the governed default
    decision = Decision.HOLD
    rationale = generate_rationale(decision, inputs, deliberation, confidence_required)
    return DecisionResult(
        decision=decision,
        rationale=rationale,
        ledger_type=LedgerType.NON_ACTION,
        deliberation=deliberation,
    )
