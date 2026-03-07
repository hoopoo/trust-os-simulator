"""
Trust OS Audit Ledger

Manages the chronological event log of all governance decisions.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List


class AuditLedger:
    """Stores audit entries for all governance evaluations."""

    def __init__(self) -> None:
        self._entries: List[Dict[str, Any]] = []

    def append(
        self,
        signal: int,
        risk: int,
        confidence: float,
        volatility: int,
        observation_state: str,
        consensus_score: float,
        decision: str,
        rationale: str,
        ledger_type: str,
        policy_profile: str = "Balanced",
    ) -> Dict[str, Any]:
        """Append a new entry and return it."""
        entry = {
            "Time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "Signal": signal,
            "Risk": risk,
            "Confidence": f"{confidence:.2f}",
            "Volatility": volatility,
            "Obs. State": observation_state,
            "Consensus": f"{consensus_score:.1f}",
            "Decision": decision,
            "Rationale": rationale,
            "Ledger Type": ledger_type,
            "Policy": policy_profile,
        }
        self._entries.append(entry)
        return entry

    @property
    def entries(self) -> List[Dict[str, Any]]:
        return self._entries

    def clear(self) -> None:
        self._entries.clear()
