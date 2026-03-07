"""
Trust OS HOLD Duration Tracker

Tracks consecutive HOLD cycles, duration, and re-evaluation state.
Makes governed waiting visible and auditable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class HoldState:
    """Current state of HOLD tracking."""

    hold_count: int = 0
    hold_start_time: Optional[datetime] = None
    hold_duration_seconds: float = 0.0
    reevaluation_active: bool = False

    @property
    def duration_display(self) -> str:
        """Human-readable duration string."""
        secs = int(self.hold_duration_seconds)
        if secs < 60:
            return f"{secs}s"
        mins = secs // 60
        remaining = secs % 60
        if mins < 60:
            return f"{mins}m {remaining}s"
        hours = mins // 60
        remaining_mins = mins % 60
        return f"{hours}h {remaining_mins}m"


class HoldTracker:
    """
    Tracks consecutive HOLD cycles and duration.

    When decision == HOLD:
        hold_count += 1
        hold_duration = current_time - hold_start_time

    When decision != HOLD:
        hold_count = 0
        hold_duration = 0
        hold_start_time = None
    """

    def __init__(self) -> None:
        self._hold_count: int = 0
        self._hold_start_time: Optional[datetime] = None

    def update(self, decision_is_hold: bool) -> HoldState:
        """
        Update tracker based on latest decision.

        Returns the current HoldState after update.
        """
        now = datetime.now(timezone.utc)

        if decision_is_hold:
            self._hold_count += 1
            if self._hold_start_time is None:
                self._hold_start_time = now

            duration = (now - self._hold_start_time).total_seconds()
            return HoldState(
                hold_count=self._hold_count,
                hold_start_time=self._hold_start_time,
                hold_duration_seconds=duration,
                reevaluation_active=True,
            )
        else:
            self._hold_count = 0
            self._hold_start_time = None
            return HoldState(
                hold_count=0,
                hold_start_time=None,
                hold_duration_seconds=0.0,
                reevaluation_active=False,
            )

    def get_state(self) -> HoldState:
        """Get current hold state without updating."""
        if self._hold_start_time is not None:
            now = datetime.now(timezone.utc)
            duration = (now - self._hold_start_time).total_seconds()
            return HoldState(
                hold_count=self._hold_count,
                hold_start_time=self._hold_start_time,
                hold_duration_seconds=duration,
                reevaluation_active=True,
            )
        return HoldState()

    def reset(self) -> None:
        """Reset the tracker."""
        self._hold_count = 0
        self._hold_start_time = None
