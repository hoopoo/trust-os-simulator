"""
Trust OS Charts

Time-series visualization for risk, confidence, volatility, decision states,
and consensus score vs thresholds.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import pandas as pd
import streamlit as st


def render_time_series_charts(
    chart_data: Dict[str, List],
    policy_threshold: Optional[int] = None,
    escalation_threshold: Optional[int] = None,
) -> None:
    """Render time-series charts from buffer data.

    Args:
        chart_data: Dict with Cycle, Risk, Confidence, Volatility, Decision, Consensus keys.
        policy_threshold: Current policy threshold for overlay on consensus chart.
        escalation_threshold: Current escalation threshold for overlay on consensus chart.
    """
    if not chart_data["Cycle"]:
        st.markdown(
            '<div style="color: #555; font-style: italic; padding: 0.5rem;">'
            "No simulation data yet. Evaluate or start auto-simulation to populate charts.</div>",
            unsafe_allow_html=True,
        )
        return

    df = pd.DataFrame(chart_data)
    df = df.set_index("Cycle")

    # Row 1: Risk / Confidence / Volatility
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown(
            '<div class="metric-label" style="margin-bottom:0.3rem;">Risk Over Time</div>',
            unsafe_allow_html=True,
        )
        st.line_chart(df[["Risk"]], color=["#c65a5a"], height=180)

        st.markdown(
            '<div class="metric-label" style="margin-bottom:0.3rem;">Volatility Over Time</div>',
            unsafe_allow_html=True,
        )
        st.line_chart(df[["Volatility"]], color=["#d4a44a"], height=180)

    with chart_col2:
        st.markdown(
            '<div class="metric-label" style="margin-bottom:0.3rem;">Confidence Over Time</div>',
            unsafe_allow_html=True,
        )
        st.line_chart(df[["Confidence"]], color=["#3ba99c"], height=180)

        st.markdown(
            '<div class="metric-label" style="margin-bottom:0.3rem;">Decision State Over Time</div>',
            unsafe_allow_html=True,
        )
        # Decision chart: HOLD=0, ACT=1, ESCALATE=2
        st.line_chart(df[["Decision"]], color=["#c9a227"], height=180)
        st.markdown(
            '<div style="color:#666; font-size:0.7rem;">0 = HOLD &nbsp;&nbsp; 1 = ACT &nbsp;&nbsp; 2 = ESCALATE</div>',
            unsafe_allow_html=True,
        )

    # Row 2: Consensus vs Thresholds
    st.markdown(
        '<div class="metric-label" style="margin-bottom:0.3rem; margin-top:1rem;">'
        "Consensus Score vs Policy &amp; Escalation Thresholds</div>",
        unsafe_allow_html=True,
    )

    consensus_df = df[["Consensus"]].copy()
    if policy_threshold is not None:
        consensus_df["Policy Threshold"] = policy_threshold
    if escalation_threshold is not None:
        consensus_df["Escalation Threshold"] = escalation_threshold

    colors = ["#c9a227"]  # Consensus
    if policy_threshold is not None:
        colors.append("#3ba99c")  # Policy threshold
    if escalation_threshold is not None:
        colors.append("#c65a5a")  # Escalation threshold

    st.line_chart(consensus_df, color=colors, height=200)
    st.markdown(
        '<div style="color:#666; font-size:0.7rem;">'
        '<span style="color:#c9a227;">\u25cf Consensus</span> &nbsp;&nbsp; '
        '<span style="color:#3ba99c;">\u25cf Policy Threshold</span> &nbsp;&nbsp; '
        '<span style="color:#c65a5a;">\u25cf Escalation Threshold</span>'
        "</div>",
        unsafe_allow_html=True,
    )
