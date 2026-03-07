"""
Trust OS HOLD Duration Tracker

Tracks consecutive HOLD cycles, duration in cycles, re-evaluation cadence,
and the latest decision transition. Makes governed waiting visible and auditable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class HoldState:
    """Current state of HOLD tracking."""

    hold_count: int = 0
    hold_duration_cycles: int = 0
    next_review_cycle: Optional[int] = None
    last_transition: Optional[str] = None
    reevaluation_active: bool = False

    @property
    def duration_display(self) -> str:
        """Human-readable duration string in cycles."""
        if self.hold_duration_cycles == 0:
            return "0 cycles"
        if self.hold_duration_cycles == 1:
            return "1 cycle"
        return f"{self.hold_duration_cycles} cycles"

    @property
    def next_review_display(self) -> str:
        """Human-readable next review cycle."""
        if self.next_review_cycle is not None:
            return f"cycle {self.next_review_cycle}"
        return "\u2014"


def _compute_review_cadence(hold_count: int) -> int:
    """
    Compute the number of cycles until next review based on HOLD streak length.

    Re-evaluation cadence:
    - first HOLD: next review at next cycle (+1)
    - HOLD cycles 2-3: review after 2 cycles (+2)
    - HOLD cycles 4+: review after 3 cycles (+3)
    """
    if hold_count <= 1:
        return 1
    elif hold_count <= 3:
        return 2
    else:
        return 3


class HoldTracker:
    """
    Tracks consecutive HOLD cycles, duration, transitions, and review cadence.

    When decision == HOLD:
        hold_count += 1
        hold_duration_cycles += 1

    When decision != HOLD:
        hold_count = 0
        hold_duration_cycles = 0
    """

    def __init__(self) -> None:
        self._hold_count: int = 0
        self._current_cycle: int = 0
        self._last_decision: Optional[str] = None
        self._last_transition: Optional[str] = None

    def update(self, decision_name: str, current_cycle: int) -> HoldState:
        """
        Update tracker based on latest decision.

        Args:
            decision_name: The decision string ("HOLD", "ACT", or "ESCALATE").
            current_cycle: The current simulation cycle number.

        Returns the current HoldState after update.
        """
        self._current_cycle = current_cycle
        decision_is_hold = decision_name == "HOLD"

        # Track transition
        if self._last_decision is not None and decision_name != self._last_decision:
            self._last_transition = f"{self._last_decision} \u2192 {decision_name}"

        self._last_decision = decision_name

        if decision_is_hold:
            self._hold_count += 1

            cadence = _compute_review_cadence(self._hold_count)
            next_review = current_cycle + cadence

            return HoldState(
                hold_count=self._hold_count,
                hold_duration_cycles=self._hold_count,
                next_review_cycle=next_review,
                last_transition=self._last_transition,
                reevaluation_active=True,
            )
        else:
            self._hold_count = 0
            return HoldState(
                hold_count=0,
                hold_duration_cycles=0,
                next_review_cycle=None,
                last_transition=self._last_transition,
                reevaluation_active=False,
            )

    def get_state(self) -> HoldState:
        """Get current hold state without updating."""
        if self._hold_count > 0:
            cadence = _compute_review_cadence(self._hold_count)
            next_review = self._current_cycle + cadence
            return HoldState(
                hold_count=self._hold_count,
                hold_duration_cycles=self._hold_count,
                next_review_cycle=next_review,
                last_transition=self._last_transition,
                reevaluation_active=True,
            )
        return HoldState(last_transition=self._last_transition)

    def reset(self) -> None:
        """Reset the tracker."""
        self._hold_count = 0
        self._current_cycle = 0
        self._last_decision = None
        self._last_transition = None
