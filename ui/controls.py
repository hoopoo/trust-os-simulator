"""
Trust OS UI Controls

Reusable control components for the simulator interface.
"""

from __future__ import annotations

import streamlit as st

from core.policy_profiles import POLICY_PROFILES, PolicyProfile


def render_policy_profile_display(profile: PolicyProfile) -> None:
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


def render_auto_sim_controls() -> None:
    """Render auto-simulation toggle and speed selector. Returns are managed via session state."""
    sim_col1, sim_col2 = st.columns([1, 1])
    with sim_col1:
        st.toggle("Auto Simulation", key="auto_sim_enabled")
    with sim_col2:
        st.selectbox(
            "Speed",
            ["1s", "3s", "5s"],
            key="auto_sim_speed",
            disabled=not st.session_state.get("auto_sim_enabled", False),
        )
