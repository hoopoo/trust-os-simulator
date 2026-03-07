"""
Trust OS Simulator v0.1

A governance kernel for intervention, restraint, and accountable waiting.
Trust OS governs when systems should act, and when they should wait.
"""

import csv
import io
import random
from datetime import datetime, timezone

import streamlit as st

from core.decision_engine import (
    Decision,
    DecisionResult,
    ObservationState,
    SignalInputs,
    evaluate,
)
from core.presets import PRESETS


# ---------------------------------------------------------------------------
# Page config & custom styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Trust OS Simulator v0.1",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def load_css() -> None:
    """Inject custom CSS for the dark cybernetic theme."""
    st.markdown(
        """
        <style>
        /* Global theme */
        .stApp {
            background-color: #0b0b0b;
            color: #e5e5e5;
        }
        section[data-testid="stSidebar"] {
            background-color: #111111;
        }
        /* Headers */
        h1, h2, h3, h4 {
            color: #c9a227 !important;
            font-family: 'Courier New', monospace;
        }
        .subtitle {
            color: #888;
            font-size: 0.95rem;
            font-style: italic;
            margin-top: -1rem;
            margin-bottom: 1.5rem;
        }
        /* Panels */
        div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #141414;
            border: 1px solid #2a2a2a;
            border-radius: 8px;
        }
        /* Decision badges */
        .decision-badge {
            border-radius: 12px;
            padding: 1.2rem 1rem;
            text-align: center;
            margin-bottom: 0.5rem;
        }
        .decision-badge h1 {
            margin: 0 !important;
            padding: 0 !important;
            font-size: 2.8rem !important;
            letter-spacing: 6px;
        }
        .badge-hold {
            background-color: #1a1700;
            border: 2px solid #c9a227;
        }
        .badge-hold h1 { color: #c9a227 !important; }
        .badge-act {
            background-color: #0a1a18;
            border: 2px solid #3ba99c;
        }
        .badge-act h1 { color: #3ba99c !important; }
        .badge-escalate {
            background-color: #1a0a0a;
            border: 2px solid #c65a5a;
        }
        .badge-escalate h1 { color: #c65a5a !important; }
        /* Action type label */
        .action-type {
            text-align: center;
            font-size: 0.85rem;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-top: 0.3rem;
            color: #888;
        }
        /* Rationale box */
        .rationale-box {
            background-color: #141414;
            border-left: 3px solid #c9a227;
            padding: 0.8rem 1rem;
            margin-top: 0.8rem;
            font-style: italic;
            color: #bbb;
            font-size: 0.9rem;
            line-height: 1.5;
        }
        /* Metric display */
        .metric-block {
            background-color: #1a1a1a;
            border: 1px solid #2a2a2a;
            border-radius: 6px;
            padding: 0.6rem 0.8rem;
            margin-bottom: 0.4rem;
        }
        .metric-label {
            color: #777;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .metric-value {
            color: #e5e5e5;
            font-size: 1.15rem;
            font-weight: bold;
            font-family: 'Courier New', monospace;
        }
        /* State colors */
        .state-stable { color: #3ba99c !important; }
        .state-watch { color: #c9a227 !important; }
        .state-uncertain { color: #d4a44a !important; }
        .state-critical { color: #c65a5a !important; }
        /* Ledger type colors */
        .ledger-action { color: #3ba99c; font-weight: bold; }
        .ledger-nonaction { color: #c9a227; font-weight: bold; }
        .ledger-escalation { color: #c65a5a; font-weight: bold; }
        /* Slider labels */
        .stSlider label {
            color: #ccc !important;
        }
        /* Table styling */
        .stDataFrame {
            background-color: #141414;
        }
        /* Button styling */
        .stButton > button {
            border: 1px solid #c9a227;
            color: #c9a227;
            background-color: #1a1700;
            font-family: 'Courier New', monospace;
            letter-spacing: 1px;
        }
        .stButton > button:hover {
            border-color: #e5c34a;
            color: #e5c34a;
            background-color: #2a2200;
        }
        /* Selectbox */
        .stSelectbox label {
            color: #ccc !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


load_css()

# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
if "ledger" not in st.session_state:
    st.session_state.ledger = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "active_preset" not in st.session_state:
    st.session_state.active_preset = "Custom"

# Initialize slider values in session state (only on first run)
for _key, _default in [
    ("slider_signal", 50),
    ("slider_risk", 50),
    ("slider_confidence", 0.50),
    ("slider_volatility", 50),
    ("slider_policy", 60),
    ("slider_escalation", 85),
]:
    if _key not in st.session_state:
        st.session_state[_key] = _default


def _apply_preset(name: str) -> None:
    """Write preset values into session-state slider keys and rerun."""
    if name in PRESETS:
        p = PRESETS[name]
        st.session_state.slider_signal = int(p.signal_strength)
        st.session_state.slider_risk = int(p.risk_score)
        st.session_state.slider_confidence = p.confidence_score
        st.session_state.slider_volatility = int(p.volatility)
        st.session_state.slider_policy = int(p.policy_threshold)
        st.session_state.slider_escalation = int(p.escalation_threshold)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("# ◈ Trust OS Simulator v0.1")
st.markdown(
    '<p class="subtitle">A governance kernel for intervention, restraint, and accountable waiting</p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Layout: 3 columns + bottom ledger
# ---------------------------------------------------------------------------
col_input, col_delib, col_decision = st.columns([1, 1, 1], gap="large")

# ======================== LEFT PANEL: Signal Inputs ========================
with col_input:
    st.markdown("### ⟐ Signal Inputs")

    # Preset selector – on_change callback updates slider session-state keys
    def _on_preset_change() -> None:
        name = st.session_state.preset_selector
        if name != "Custom":
            _apply_preset(name)
        st.session_state.active_preset = name

    preset_col1, preset_col2 = st.columns([2, 1])
    with preset_col1:
        preset_choice = st.selectbox(
            "Preset",
            ["Custom", "Normal", "Uncertain", "Crisis"],
            key="preset_selector",
            on_change=_on_preset_change,
        )

    signal_strength = st.slider(
        "Signal Strength", 0, 100, key="slider_signal"
    )
    risk_score = st.slider("Risk Score", 0, 100, key="slider_risk")
    confidence_score = st.slider(
        "Confidence Score", 0.0, 1.0, step=0.01, key="slider_confidence"
    )
    volatility = st.slider("Volatility", 0, 100, key="slider_volatility")
    policy_threshold = st.slider(
        "Policy Threshold", 0, 100, key="slider_policy"
    )
    escalation_threshold = st.slider(
        "Escalation Threshold", 0, 100, key="slider_escalation"
    )

    st.markdown("---")

    # Action buttons
    btn_col1, btn_col2, btn_col3 = st.columns(3)
    with btn_col1:
        evaluate_pressed = st.button("◈ Evaluate", use_container_width=True)
    with btn_col2:
        random_pressed = st.button("⟳ Random", use_container_width=True)
    with btn_col3:
        reset_pressed = st.button("✕ Reset", use_container_width=True)

# Handle random signal generation
if random_pressed:
    st.session_state.slider_signal = random.randint(0, 100)
    st.session_state.slider_risk = random.randint(0, 100)
    st.session_state.slider_confidence = round(random.uniform(0.0, 1.0), 2)
    st.session_state.slider_volatility = random.randint(0, 100)
    st.session_state.preset_selector = "Custom"
    st.rerun()

# Handle reset
if reset_pressed:
    st.session_state.ledger = []
    st.session_state.last_result = None
    st.session_state.preset_selector = "Custom"
    st.session_state.slider_signal = 50
    st.session_state.slider_risk = 50
    st.session_state.slider_confidence = 0.50
    st.session_state.slider_volatility = 50
    st.session_state.slider_policy = 60
    st.session_state.slider_escalation = 85
    st.rerun()


# ---------------------------------------------------------------------------
# Evaluate
# ---------------------------------------------------------------------------
def run_evaluation() -> DecisionResult:
    """Run the governance kernel evaluation."""
    inputs = SignalInputs(
        signal_strength=signal_strength,
        risk_score=risk_score,
        confidence_score=confidence_score,
        volatility=volatility,
        policy_threshold=policy_threshold,
        escalation_threshold=escalation_threshold,
    )
    return evaluate(inputs)


# Always compute current state for display
current_result = run_evaluation()

# If evaluate pressed, also append to ledger
if evaluate_pressed:
    st.session_state.last_result = current_result
    ledger_entry = {
        "Time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "Signal": signal_strength,
        "Risk": risk_score,
        "Confidence": f"{confidence_score:.2f}",
        "Volatility": volatility,
        "Obs. State": current_result.deliberation.observation_state.value,
        "Consensus": f"{current_result.deliberation.consensus_score:.1f}",
        "Decision": current_result.decision.value,
        "Rationale": current_result.rationale,
        "Ledger Type": current_result.ledger_type.value,
    }
    st.session_state.ledger.append(ledger_entry)

# Use last evaluated result for display, fallback to current
display_result = st.session_state.last_result or current_result


# ==================== MIDDLE PANEL: Deliberation State =====================
with col_delib:
    st.markdown("### ⟐ Deliberation State")

    delib = current_result.deliberation

    # Observation State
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

    # Consensus Score
    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Consensus Score</div>
            <div class="metric-value">{delib.consensus_score:.1f}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Policy Check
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

    # Monitoring Recommendation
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

    # Visual separator
    st.markdown("---")

    # Input summary
    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Current Input Summary</div>
            <div style="color: #999; font-size: 0.8rem; font-family: 'Courier New', monospace; margin-top: 0.3rem; line-height: 1.6;">
                SIG: {signal_strength} &nbsp;│&nbsp; RSK: {risk_score} &nbsp;│&nbsp; CNF: {confidence_score:.2f}<br>
                VOL: {volatility} &nbsp;│&nbsp; POL: {policy_threshold} &nbsp;│&nbsp; ESC: {escalation_threshold}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ===================== RIGHT PANEL: Decision Output ========================
with col_decision:
    st.markdown("### ⟐ Decision Output")

    # Decision badge
    badge_class = {
        Decision.HOLD: "badge-hold",
        Decision.ACT: "badge-act",
        Decision.ESCALATE: "badge-escalate",
    }[current_result.decision]

    action_type_map = {
        Decision.HOLD: "non-action",
        Decision.ACT: "intervention",
        Decision.ESCALATE: "escalation",
    }

    st.markdown(
        f"""
        <div class="decision-badge {badge_class}">
            <h1>{current_result.decision.value}</h1>
        </div>
        <div class="action-type">{action_type_map[current_result.decision]}</div>
        """,
        unsafe_allow_html=True,
    )

    # Rationale
    st.markdown(
        f"""
        <div class="rationale-box">
            {current_result.rationale}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Ledger type indicator
    ledger_class = {
        Decision.HOLD: "ledger-nonaction",
        Decision.ACT: "ledger-action",
        Decision.ESCALATE: "ledger-escalation",
    }[current_result.decision]

    st.markdown(
        f"""
        <div style="margin-top: 1rem; text-align: center;">
            <span class="{ledger_class}" style="font-size: 0.85rem; letter-spacing: 2px;">
                ◈ {current_result.ledger_type.value}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ====================== BOTTOM: Audit Ledger ==============================
st.markdown("---")
st.markdown("### ◈ Audit Ledger")

if st.session_state.ledger:
    # Display as table
    import pandas as pd

    df = pd.DataFrame(st.session_state.ledger)
    # Reverse to show newest first
    df_display = df.iloc[::-1].reset_index(drop=True)

    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Time": st.column_config.TextColumn("Time", width="medium"),
            "Signal": st.column_config.NumberColumn("Signal", width="small"),
            "Risk": st.column_config.NumberColumn("Risk", width="small"),
            "Confidence": st.column_config.TextColumn("Confidence", width="small"),
            "Volatility": st.column_config.NumberColumn("Volatility", width="small"),
            "Obs. State": st.column_config.TextColumn("Obs. State", width="small"),
            "Consensus": st.column_config.TextColumn("Consensus", width="small"),
            "Decision": st.column_config.TextColumn("Decision", width="small"),
            "Rationale": st.column_config.TextColumn("Rationale", width="large"),
            "Ledger Type": st.column_config.TextColumn("Ledger Type", width="small"),
        },
    )

    # CSV export
    csv_buffer = io.StringIO()
    writer = csv.DictWriter(csv_buffer, fieldnames=st.session_state.ledger[0].keys())
    writer.writeheader()
    writer.writerows(st.session_state.ledger)
    csv_data = csv_buffer.getvalue()

    st.download_button(
        label="⤓ Export Ledger to CSV",
        data=csv_data,
        file_name=f"trust_os_ledger_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
    )

    st.markdown(
        f'<div style="color: #555; font-size: 0.8rem; margin-top: 0.3rem;">'
        f"{len(st.session_state.ledger)} evaluation(s) recorded</div>",
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        '<div style="color: #555; font-style: italic; padding: 1rem;">'
        "No evaluations recorded. Press Evaluate to log a governance decision.</div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #444; font-size: 0.8rem; padding: 1rem 0;">
        <strong style="color: #c9a227;">Trust OS</strong> governs when systems should act, and when they should wait.<br>
        <span style="color: #555;">v0.1 — Reference Implementation</span>
    </div>
    """,
    unsafe_allow_html=True,
)
