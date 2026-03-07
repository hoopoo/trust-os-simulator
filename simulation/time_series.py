"""
Trust OS Time-Series Simulation

Maintains rolling buffers of signal history for visualization.
Stores the last 50 cycles of risk, confidence, volatility, and decision states.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Deque, Dict, List, Optional


# Decision state numeric mapping for charts
DECISION_NUMERIC = {
    "HOLD": 0,
    "ACT": 1,
    "ESCALATE": 2,
}

MAX_HISTORY = 50


@dataclass
class TimeSeriesPoint:
    """A single point in the time series."""

    cycle: int
    timestamp: datetime
    risk: float
    confidence: float
    volatility: float
    decision: str  # "HOLD", "ACT", "ESCALATE"
    decision_numeric: int  # 0, 1, 2
    consensus_score: float


class TimeSeriesBuffer:
    """Rolling buffer of time-series data for the last N cycles."""

    def __init__(self, max_size: int = MAX_HISTORY) -> None:
        self._max_size = max_size
        self._buffer: Deque[TimeSeriesPoint] = deque(maxlen=max_size)
        self._cycle_counter: int = 0

    def append(
        self,
        risk: float,
        confidence: float,
        volatility: float,
        decision: str,
        consensus_score: float,
    ) -> TimeSeriesPoint:
        """Append a new data point and return it."""
        self._cycle_counter += 1
        point = TimeSeriesPoint(
            cycle=self._cycle_counter,
            timestamp=datetime.now(timezone.utc),
            risk=risk,
            confidence=confidence,
            volatility=volatility,
            decision=decision,
            decision_numeric=DECISION_NUMERIC.get(decision, 0),
            consensus_score=consensus_score,
        )
        self._buffer.append(point)
        return point

    @property
    def cycle_count(self) -> int:
        return self._cycle_counter

    @property
    def points(self) -> List[TimeSeriesPoint]:
        return list(self._buffer)

    def to_chart_data(self) -> Dict[str, List]:
        """Convert buffer to dict of lists suitable for charting."""
        points = self.points
        if not points:
            return {
                "Cycle": [],
                "Risk": [],
                "Confidence": [],
                "Volatility": [],
                "Decision": [],
                "Consensus": [],
            }
        return {
            "Cycle": [p.cycle for p in points],
            "Risk": [p.risk for p in points],
            "Confidence": [p.confidence * 100 for p in points],  # Scale to 0-100
            "Volatility": [p.volatility for p in points],
            "Decision": [p.decision_numeric for p in points],
            "Consensus": [p.consensus_score for p in points],
        }

    def clear(self) -> None:
        """Clear all history."""
        self._buffer.clear()
        self._cycle_counter = 0
