"""
Trust OS Decision Panel UI

Renders the decision badge, rationale, ledger type indicator,
and deliberation state panel.
"""

from __future__ import annotations

import streamlit as st

from core.decision_engine import Decision, DecisionResult, ObservationState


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
                \u25c8 {result.ledger_type.value}
            </span>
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
