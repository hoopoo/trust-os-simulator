"""
Trust OS Silence Ledger

A dedicated ledger that records HOLD decisions and their rationale.
Makes non-action auditable with trend detection and next review cycles.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List


class SilenceLedger:
    """
    Records HOLD decisions with context for auditability.

    Each entry includes:
    - Cycle number
    - Timestamp
    - Risk, Confidence, Volatility
    - Reason for HOLD
    - Next review cycle
    - Trend information
    """

    def __init__(self) -> None:
        self._entries: List[Dict[str, Any]] = []

    def append(
        self,
        cycle: int,
        risk: int,
        confidence: float,
        volatility: int,
        reason: str,
        risk_trend: str,
        confidence_trend: str,
        volatility_trend: str,
    ) -> Dict[str, Any]:
        """Record a HOLD decision in the silence ledger."""
        entry = {
            "Cycle": cycle,
            "Timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
            "Risk": risk,
            "Confidence": f"{confidence:.2f}",
            "Volatility": volatility,
            "Reason": reason,
            "Next Review": f"cycle {cycle + 1}",
            "Risk Trend": risk_trend,
            "Conf. Trend": confidence_trend,
            "Vol. Trend": volatility_trend,
        }
        self._entries.append(entry)
        return entry

    @property
    def entries(self) -> List[Dict[str, Any]]:
        return self._entries

    def clear(self) -> None:
        self._entries.clear()
