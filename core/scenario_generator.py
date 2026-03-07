"""
Trust OS Scenario Generator

Generates evolving signal states for auto-simulation mode.
Supports Normal Drift, Uncertain Drift, and Crisis Emergence scenarios.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class ScenarioConfig:
    """Configuration for a drift scenario."""

    name: str
    risk_delta: Tuple[int, int]
    volatility_delta: Tuple[int, int]
    confidence_delta: Tuple[float, float]
    description: str


SCENARIOS: Dict[str, ScenarioConfig] = {
    "Normal Drift": ScenarioConfig(
        name="Normal Drift",
        risk_delta=(-2, 2),
        volatility_delta=(-3, 3),
        confidence_delta=(-0.05, 0.05),
        description="Mostly HOLD. Gentle signal fluctuation.",
    ),
    "Uncertain Drift": ScenarioConfig(
        name="Uncertain Drift",
        risk_delta=(-5, 5),
        volatility_delta=(-10, 10),
        confidence_delta=(-0.1, 0.1),
        description="HOLD dominant, occasionally ACT. Wider oscillations.",
    ),
    "Crisis Emergence": ScenarioConfig(
        name="Crisis Emergence",
        risk_delta=(3, 8),
        volatility_delta=(2, 6),
        confidence_delta=(-0.05, 0.05),
        description="Risk escalates steadily. Expect ACT and ESCALATE.",
    ),
}


def generate_next_state(
    current_risk: int,
    current_volatility: int,
    current_confidence: float,
    current_signal: int,
    scenario: ScenarioConfig,
) -> Tuple[int, int, float, int]:
    """
    Generate the next signal state based on the scenario drift rules.

    Returns: (risk, volatility, confidence, signal_strength)
    """
    risk = current_risk + random.randint(*scenario.risk_delta)
    risk = max(0, min(100, risk))

    volatility = current_volatility + random.randint(*scenario.volatility_delta)
    volatility = max(0, min(100, volatility))

    confidence = current_confidence + round(
        random.uniform(*scenario.confidence_delta), 2
    )
    confidence = max(0.0, min(1.0, round(confidence, 2)))

    # Signal strength drifts similarly to risk
    signal = current_signal + random.randint(
        scenario.risk_delta[0], scenario.risk_delta[1]
    )
    signal = max(0, min(100, signal))

    return risk, volatility, confidence, signal
