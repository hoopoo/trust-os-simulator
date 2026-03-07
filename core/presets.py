"""
Trust OS Preset Configurations

Pre-configured signal profiles for common governance scenarios.
"""

from core.decision_engine import SignalInputs

PRESETS = {
    "Normal": SignalInputs(
        signal_strength=35,
        risk_score=25,
        confidence_score=0.65,
        volatility=20,
        policy_threshold=60,
        escalation_threshold=85,
    ),
    "Uncertain": SignalInputs(
        signal_strength=60,
        risk_score=55,
        confidence_score=0.45,
        volatility=75,
        policy_threshold=60,
        escalation_threshold=85,
    ),
    "Crisis": SignalInputs(
        signal_strength=90,
        risk_score=88,
        confidence_score=0.82,
        volatility=50,
        policy_threshold=60,
        escalation_threshold=85,
    ),
}
