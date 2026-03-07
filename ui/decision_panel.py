"""
Trust OS Decision Panel UI

Renders the decision badge, rationale, and HOLD status card.
"""

from __future__ import annotations

import streamlit as st

from core.decision_engine import Decision, DecisionResult, ObservationState
from core.hold_tracker import HoldState


def render_decision_badge(result: DecisionResult) -> None:
    """Render the main decision badge with action type."""
    badge_class = {
        Decision.HOLD: "badge-hold",
        Decision.ACT: "badge-act",
        Decision.ESCALATE: "badge-escalate",
    }[result.decision]

    action_type_map = {
        Decision.HOLD: "non-action",
        Decision.ACT: "intervention",
        Decision.ESCALATE: "escalation",
    }

    st.markdown(
        f"""
        <div class="decision-badge {badge_class}">
            <h1>{result.decision.value}</h1>
        </div>
        <div class="action-type">{action_type_map[result.decision]}</div>
        """,
        unsafe_allow_html=True,
    )


def render_rationale(result: DecisionResult) -> None:
    """Render the rationale box."""
    st.markdown(
        f"""
        <div class="rationale-box">
            {result.rationale}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_ledger_type(result: DecisionResult) -> None:
    """Render the ledger type indicator."""
    ledger_class = {
        Decision.HOLD: "ledger-nonaction",
        Decision.ACT: "ledger-action",
        Decision.ESCALATE: "ledger-escalation",
    }[result.decision]

    st.markdown(
        f"""
        <div style="margin-top: 1rem; text-align: center;">
            <span class="{ledger_class}" style="font-size: 0.85rem; letter-spacing: 2px;">
                ◈ {result.ledger_type.value}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hold_status(hold_state: HoldState) -> None:
    """Render the HOLD status card showing cycles, duration, and re-evaluation window."""
    if hold_state.hold_count > 0:
        border_color = "#c9a227"
        bg_color = "#1a1700"
        status_text = "active"
        status_color = "#c9a227"
    else:
        border_color = "#2a2a2a"
        bg_color = "#141414"
        status_text = "inactive"
        status_color = "#555"

    st.markdown(
        f"""
        <div style="background-color: {bg_color}; border: 1px solid {border_color};
                    border-radius: 8px; padding: 0.8rem 1rem; margin-top: 1rem;">
            <div style="color: #777; font-size: 0.75rem; text-transform: uppercase;
                        letter-spacing: 1px; margin-bottom: 0.5rem;">Hold Status</div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.3rem;">
                <span style="color: #999; font-size: 0.85rem;">HOLD cycles:</span>
                <span style="color: #e5e5e5; font-family: 'Courier New', monospace;
                             font-weight: bold;">{hold_state.hold_count}</span>
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.3rem;">
                <span style="color: #999; font-size: 0.85rem;">Duration:</span>
                <span style="color: #e5e5e5; font-family: 'Courier New', monospace;
                             font-weight: bold;">{hold_state.duration_display}</span>
            </div>
            <div style="display: flex; justify-content: space-between;">
                <span style="color: #999; font-size: 0.85rem;">Re-evaluation window:</span>
                <span style="color: {status_color}; font-family: 'Courier New', monospace;
                             font-weight: bold;">{status_text}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_deliberation_state(result: DecisionResult) -> None:
    """Render the full deliberation state panel."""
    delib = result.deliberation

    state_class = {
        ObservationState.STABLE: "state-stable",
        ObservationState.WATCH: "state-watch",
        ObservationState.UNCERTAIN: "state-uncertain",
        ObservationState.CRITICAL: "state-critical",
    }[delib.observation_state]

    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Observation State</div>
            <div class="metric-value {state_class}">{delib.observation_state.value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Consensus Score</div>
            <div class="metric-value">{delib.consensus_score:.1f}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    policy_status = "VALIDATED" if delib.policy_validated else "NOT MET"
    policy_color = "#3ba99c" if delib.policy_validated else "#888"
    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Policy Check</div>
            <div class="metric-value" style="color: {policy_color};">{policy_status}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Monitoring Recommendation</div>
            <div style="color: #bbb; font-size: 0.85rem; margin-top: 0.3rem; line-height: 1.4;">
                {delib.monitoring_recommendation}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
