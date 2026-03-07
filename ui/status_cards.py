"""
Trust OS Status Cards

Reusable status card components for HOLD status, policy profile,
and transition tracking display.
"""

from __future__ import annotations

import streamlit as st

from core.hold_tracker import HoldState
from core.policy_profiles import PolicyProfile


def render_hold_status_card(hold_state: HoldState) -> None:
    """Render the HOLD status card showing cycles, duration, next review, and transition."""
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

    transition_html = ""
    if hold_state.last_transition:
        transition_html = f"""
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.3rem;">
                <span style="color: #999; font-size: 0.85rem;">Latest transition:</span>
                <span style="color: #d4a44a; font-family: 'Courier New', monospace;
                             font-weight: bold; font-size: 0.85rem;">{hold_state.last_transition}</span>
            </div>
        """

    next_review_html = ""
    if hold_state.next_review_cycle is not None:
        next_review_html = f"""
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.3rem;">
                <span style="color: #999; font-size: 0.85rem;">Next review:</span>
                <span style="color: #e5e5e5; font-family: 'Courier New', monospace;
                             font-weight: bold;">{hold_state.next_review_display}</span>
            </div>
        """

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
            {next_review_html}
            {transition_html}
            <div style="display: flex; justify-content: space-between;">
                <span style="color: #999; font-size: 0.85rem;">Re-evaluation window:</span>
                <span style="color: {status_color}; font-family: 'Courier New', monospace;
                             font-weight: bold;">{status_text}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_policy_profile_card(profile: PolicyProfile) -> None:
    """Render the active policy profile info card."""
    st.markdown(
        f"""
        <div style="background-color: #141414; border: 1px solid #2a2a2a;
                    border-radius: 8px; padding: 0.8rem 1rem; margin-top: 0.5rem;">
            <div style="color: #777; font-size: 0.75rem; text-transform: uppercase;
                        letter-spacing: 1px; margin-bottom: 0.5rem;">Active Policy Profile</div>
            <div style="color: #c9a227; font-size: 1.1rem; font-weight: bold;
                        font-family: 'Courier New', monospace; margin-bottom: 0.5rem;">
                {profile.name}
            </div>
            <div style="color: #999; font-size: 0.8rem; font-family: 'Courier New', monospace; line-height: 1.6;">
                Policy Threshold: {profile.policy_threshold}<br>
                Escalation Threshold: {profile.escalation_threshold}<br>
                Confidence Required: {profile.confidence_required:.2f}
            </div>
            <div style="color: #666; font-size: 0.75rem; margin-top: 0.4rem; font-style: italic;">
                {profile.description}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_transition_indicator(last_transition: str | None) -> None:
    """Render standalone transition indicator for the decision panel."""
    if last_transition:
        st.markdown(
            f"""
            <div style="background-color: #141414; border: 1px solid #2a2a2a;
                        border-radius: 6px; padding: 0.5rem 0.8rem; margin-top: 0.8rem;
                        text-align: center;">
                <span style="color: #777; font-size: 0.7rem; text-transform: uppercase;
                             letter-spacing: 1px;">Latest Transition</span><br>
                <span style="color: #d4a44a; font-family: 'Courier New', monospace;
                             font-weight: bold; font-size: 1rem;">{last_transition}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
