"""
Trust OS Trend Detection

Detects rising, falling, or stable trends in signal values.
Used by the Silence Ledger to track HOLD context.
"""

from __future__ import annotations

from typing import List


def detect_trend(values: List[float], window: int = 5) -> str:
    """
    Detect trend direction from recent values.

    Args:
        values: List of recent numeric values (newest last).
        window: Number of recent values to consider.

    Returns:
        "rising", "falling", or "stable"
    """
    if len(values) < 2:
        return "stable"

    recent = values[-window:] if len(values) >= window else values

    # Compare first half average to second half average
    mid = len(recent) // 2
    if mid == 0:
        mid = 1

    first_half = recent[:mid]
    second_half = recent[mid:]

    avg_first = sum(first_half) / len(first_half)
    avg_second = sum(second_half) / len(second_half)

    diff = avg_second - avg_first
    threshold = 2.0  # Minimum change to register as a trend

    if diff > threshold:
        return "rising"
    elif diff < -threshold:
        return "falling"
    return "stable"


def compute_trends(
    risk_history: List[float],
    confidence_history: List[float],
    volatility_history: List[float],
    window: int = 5,
) -> dict:
    """
    Compute trends for all three signal dimensions.

    Returns dict with keys: risk_trend, confidence_trend, volatility_trend
    """
    return {
        "risk_trend": detect_trend(risk_history, window),
        "confidence_trend": detect_trend(
            [c * 100 for c in confidence_history], window
        ),
        "volatility_trend": detect_trend(volatility_history, window),
    }
