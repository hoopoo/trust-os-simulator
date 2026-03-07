"""
Trust OS Policy Profiles

Governance behavior depends on policy configuration.
Different profiles modify thresholds and decision logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class PolicyProfile:
    """A governance policy profile with its thresholds."""

    name: str
    policy_threshold: int
    escalation_threshold: int
    confidence_required: float
    description: str


POLICY_PROFILES: Dict[str, PolicyProfile] = {
    "Conservative": PolicyProfile(
        name="Conservative",
        policy_threshold=70,
        escalation_threshold=90,
        confidence_required=0.85,
        description="HOLD frequently. Rare intervention. High confidence required.",
    ),
    "Balanced": PolicyProfile(
        name="Balanced",
        policy_threshold=60,
        escalation_threshold=85,
        confidence_required=0.75,
        description="Moderate HOLD / ACT balance. Standard governance posture.",
    ),
    "Aggressive": PolicyProfile(
        name="Aggressive",
        policy_threshold=45,
        escalation_threshold=75,
        confidence_required=0.60,
        description="More ACT, earlier ESCALATE. Lower confidence tolerance.",
    ),
}
