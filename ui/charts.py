"""
Trust OS Charts

Time-series visualization for risk, confidence, volatility, and decision states.
"""

from __future__ import annotations

from typing import Dict, List

import pandas as pd
import streamlit as st


def render_time_series_charts(chart_data: Dict[str, List]) -> None:
    """Render time-series charts from buffer data."""
    if not chart_data["Cycle"]:
        st.markdown(
            '<div style="color: #555; font-style: italic; padding: 0.5rem;">'
            "No simulation data yet. Evaluate or start auto-simulation to populate charts.</div>",
            unsafe_allow_html=True,
        )
        return

    df = pd.DataFrame(chart_data)
    df = df.set_index("Cycle")

    # Signal charts in two columns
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
