"""
Trust OS Simulator v0.2

A governance kernel for intervention, restraint, and accountable waiting.
Trust OS governs when systems should act, and when they should wait.

v0.2 adds:
- HOLD duration tracking (cycle-based with re-evaluation cadence)
- Time-series simulation with charts (including consensus vs thresholds)
- Auto simulation mode with drift scenarios
- Manual step button for single-cycle evaluation
- Policy profiles (Conservative / Balanced / Aggressive)
- Silence ledger for non-action auditability with monitoring recommendations
- Transition tracking (HOLD → ACT, ACT → HOLD, etc.)
"""

import csv
import io
import random
import time
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from core.decision_engine import (
    Decision,
    DecisionResult,
    ObservationState,
    SignalInputs,
    evaluate,
)
from core.hold_tracker import HoldTracker, HoldState
from core.policy_profiles import POLICY_PROFILES, PolicyProfile
from core.presets import PRESETS
from core.scenario_generator import SCENARIOS, generate_next_state
from ledger.silence_ledger import SilenceLedger
from simulation.time_series import TimeSeriesBuffer
from simulation.trend_detection import compute_trends
from ui.charts import render_time_series_charts
from ui.decision_panel import (
    render_decision_badge,
    render_deliberation_state,
    render_ledger_type,
    render_rationale,
)
from ui.status_cards import (
    render_hold_status_card,
    render_policy_profile_card,
    render_transition_indicator,
)


# ---------------------------------------------------------------------------
# Page config & custom styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Trust OS Simulator v0.2",
    page_icon="\u25c8",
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
        /* Toggle */
        .stToggle label {
            color: #ccc !important;
        }
        /* Trend indicators */
        .trend-rising { color: #c65a5a; }
        .trend-falling { color: #3ba99c; }
        .trend-stable { color: #888; }
        .trend-spike { color: #ff6b6b; font-weight: bold; }
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 2px;
        }
        .stTabs [data-baseweb="tab"] {
            color: #999;
            font-family: 'Courier New', monospace;
        }
        .stTabs [aria-selected="true"] {
            color: #c9a227;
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

# HOLD tracker
if "hold_tracker" not in st.session_state:
    st.session_state.hold_tracker = HoldTracker()

if "hold_state" not in st.session_state:
    st.session_state.hold_state = HoldState()

# Time-series buffer
if "ts_buffer" not in st.session_state:
    st.session_state.ts_buffer = TimeSeriesBuffer()

# Silence ledger
if "silence_ledger" not in st.session_state:
    st.session_state.silence_ledger = SilenceLedger()

# Auto simulation
if "auto_sim_enabled" not in st.session_state:
    st.session_state.auto_sim_enabled = False

if "auto_sim_speed" not in st.session_state:
    st.session_state.auto_sim_speed = "1s"

if "auto_sim_scenario" not in st.session_state:
    st.session_state.auto_sim_scenario = "Normal Drift"

# Policy profile
if "policy_profile" not in st.session_state:
    st.session_state.policy_profile = "Balanced"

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

# Apply pending auto-sim values BEFORE widgets render
# (Streamlit forbids modifying widget-bound keys after widgets are instantiated)
if "_auto_sim_pending" in st.session_state:
    pending = st.session_state.pop("_auto_sim_pending")
    st.session_state.slider_risk = pending["risk"]
    st.session_state.slider_volatility = pending["volatility"]
    st.session_state.slider_confidence = pending["confidence"]
    st.session_state.slider_signal = pending["signal"]

# Apply pending manual step values BEFORE widgets render
if "_manual_step_pending" in st.session_state:
    pending = st.session_state.pop("_manual_step_pending")
    st.session_state.slider_risk = pending["risk"]
    st.session_state.slider_volatility = pending["volatility"]
    st.session_state.slider_confidence = pending["confidence"]
    st.session_state.slider_signal = pending["signal"]


def _apply_preset(name: str) -> None:
    """Write preset values into session-state slider keys."""
    if name in PRESETS:
        p = PRESETS[name]
        st.session_state.slider_signal = int(p.signal_strength)
        st.session_state.slider_risk = int(p.risk_score)
        st.session_state.slider_confidence = p.confidence_score
        st.session_state.slider_volatility = int(p.volatility)
        st.session_state.slider_policy = int(p.policy_threshold)
        st.session_state.slider_escalation = int(p.escalation_threshold)


def _apply_policy_profile() -> None:
    """Apply selected policy profile thresholds to sliders."""
    profile_name = st.session_state.policy_profile
    if profile_name in POLICY_PROFILES:
        profile = POLICY_PROFILES[profile_name]
        st.session_state.slider_policy = profile.policy_threshold
        st.session_state.slider_escalation = profile.escalation_threshold


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("# \u25c8 Trust OS Simulator v0.2")
st.markdown(
    '<p class="subtitle">A governance kernel for intervention, restraint, and accountable waiting</p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Layout: 3 columns + bottom sections
# ---------------------------------------------------------------------------
col_input, col_delib, col_decision = st.columns([1, 1, 1], gap="large")

# ======================== LEFT PANEL: Signal Inputs ========================
with col_input:
    st.markdown("### \u27d0 Signal Inputs")

    # Preset selector
    def _on_preset_change() -> None:
        name = st.session_state.preset_selector
        if name != "Custom":
            _apply_preset(name)
        st.session_state.active_preset = name

    preset_col1, preset_col2 = st.columns([2, 1])
    with preset_col1:
        st.selectbox(
            "Preset",
            ["Custom", "Normal", "Uncertain", "Crisis"],
            key="preset_selector",
            on_change=_on_preset_change,
        )

    # Policy profile selector
    def _on_policy_change() -> None:
        _apply_policy_profile()

    st.selectbox(
        "Policy Profile",
        list(POLICY_PROFILES.keys()),
        key="policy_profile",
        on_change=_on_policy_change,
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
    btn_col1, btn_col2, btn_col3, btn_col4 = st.columns(4)
    with btn_col1:
        evaluate_pressed = st.button("\u25c8 Evaluate", use_container_width=True)
    with btn_col2:
        manual_step_pressed = st.button("\u25b6 Step", use_container_width=True)
    with btn_col3:
        random_pressed = st.button("\u27f3 Random", use_container_width=True)
    with btn_col4:
        reset_pressed = st.button("\u2715 Reset", use_container_width=True)

    st.markdown("---")

    # Auto simulation controls
    st.markdown(
        '<div class="metric-label" style="margin-bottom:0.3rem;">Auto Simulation</div>',
        unsafe_allow_html=True,
    )
    sim_col1, sim_col2 = st.columns([1, 1])
    with sim_col1:
        st.toggle("Enable", key="auto_sim_enabled")
    with sim_col2:
        st.selectbox(
            "Speed",
            ["1s", "3s", "5s"],
            key="auto_sim_speed",
            disabled=not st.session_state.auto_sim_enabled,
        )
    st.selectbox(
        "Scenario",
        list(SCENARIOS.keys()),
        key="auto_sim_scenario",
        disabled=not st.session_state.auto_sim_enabled,
    )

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
    st.session_state.hold_tracker = HoldTracker()
    st.session_state.hold_state = HoldState()
    st.session_state.ts_buffer = TimeSeriesBuffer()
    st.session_state.silence_ledger = SilenceLedger()
    st.session_state.auto_sim_enabled = False
    st.session_state.policy_profile = "Balanced"
    st.rerun()


# ---------------------------------------------------------------------------
# Evaluate
# ---------------------------------------------------------------------------
def run_evaluation() -> DecisionResult:
    """Run the governance kernel evaluation."""
    profile = POLICY_PROFILES.get(
        st.session_state.policy_profile,
        POLICY_PROFILES["Balanced"],
    )
    inputs = SignalInputs(
        signal_strength=signal_strength,
        risk_score=risk_score,
        confidence_score=confidence_score,
        volatility=volatility,
        policy_threshold=policy_threshold,
        escalation_threshold=escalation_threshold,
    )
    return evaluate(inputs, confidence_required=profile.confidence_required)


def record_evaluation(
    result: DecisionResult,
    sig: int,
    rsk: int,
    conf: float,
    vol: int,
) -> None:
    """Record an evaluation to all ledgers and trackers."""
    profile_name = st.session_state.policy_profile
    cycle = st.session_state.ts_buffer.cycle_count + 1  # Next cycle

    # Update hold tracker with decision name and cycle
    decision_name = result.decision.value
    st.session_state.hold_state = st.session_state.hold_tracker.update(
        decision_name, cycle
    )

    # Update time-series buffer
    st.session_state.ts_buffer.append(
        risk=rsk,
        confidence=conf,
        volatility=vol,
        decision=result.decision.value,
        consensus_score=result.deliberation.consensus_score,
    )

    # Append to audit ledger
    transition_text = st.session_state.hold_state.last_transition or ""
    ledger_entry = {
        "Cycle": cycle,
        "Time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "Signal": sig,
        "Risk": rsk,
        "Confidence": f"{conf:.2f}",
        "Volatility": vol,
        "Obs. State": result.deliberation.observation_state.value,
        "Consensus": f"{result.deliberation.consensus_score:.1f}",
        "Decision": result.decision.value,
        "Rationale": result.rationale,
        "Ledger Type": result.ledger_type.value,
        "Policy": profile_name,
        "Transition": transition_text,
    }
    st.session_state.ledger.append(ledger_entry)

    # Silence ledger for HOLD decisions
    if result.decision == Decision.HOLD:
        ts_data = st.session_state.ts_buffer.to_chart_data()
        trends = compute_trends(
            risk_history=list(ts_data["Risk"]),
            confidence_history=[c / 100.0 for c in ts_data["Confidence"]],
            volatility_history=list(ts_data["Volatility"]),
        )

        hold_state = st.session_state.hold_state
        next_review = hold_state.next_review_cycle if hold_state.next_review_cycle else cycle + 1
        monitoring_rec = result.deliberation.monitoring_recommendation

        st.session_state.silence_ledger.append(
            cycle=cycle,
            risk=rsk,
            confidence=conf,
            volatility=vol,
            reason=result.rationale,
            risk_trend=trends["risk_trend"],
            confidence_trend=trends["confidence_trend"],
            volatility_trend=trends["volatility_trend"],
            next_review_cycle=next_review,
            monitoring_recommendation=monitoring_rec,
        )

    st.session_state.last_result = result


# Always compute current state for display
current_result = run_evaluation()

# If evaluate pressed, record it
if evaluate_pressed:
    record_evaluation(
        current_result,
        sig=signal_strength,
        rsk=risk_score,
        conf=confidence_score,
        vol=volatility,
    )

# Handle manual step (single cycle advance using current scenario)
if manual_step_pressed:
    scenario_name = st.session_state.auto_sim_scenario
    scenario = SCENARIOS.get(scenario_name, SCENARIOS["Normal Drift"])

    new_risk, new_vol, new_conf, new_sig = generate_next_state(
        current_risk=st.session_state.slider_risk,
        current_volatility=st.session_state.slider_volatility,
        current_confidence=st.session_state.slider_confidence,
        current_signal=st.session_state.slider_signal,
        scenario=scenario,
    )

    # Store pending values for next rerun (applied before widgets render)
    st.session_state["_manual_step_pending"] = {
        "risk": new_risk,
        "volatility": new_vol,
        "confidence": new_conf,
        "signal": new_sig,
    }

    # Evaluate with new values
    profile = POLICY_PROFILES.get(
        st.session_state.policy_profile, POLICY_PROFILES["Balanced"]
    )
    step_inputs = SignalInputs(
        signal_strength=new_sig,
        risk_score=new_risk,
        confidence_score=new_conf,
        volatility=new_vol,
        policy_threshold=st.session_state.slider_policy,
        escalation_threshold=st.session_state.slider_escalation,
    )
    step_result = evaluate(step_inputs, confidence_required=profile.confidence_required)

    record_evaluation(
        step_result,
        sig=new_sig,
        rsk=new_risk,
        conf=new_conf,
        vol=new_vol,
    )
    st.rerun()


# ==================== MIDDLE PANEL: Deliberation State =====================
with col_delib:
    st.markdown("### \u27d0 Deliberation State")
    render_deliberation_state(current_result)

    st.markdown("---")

    # Input summary
    st.markdown(
        f"""
        <div class="metric-block">
            <div class="metric-label">Current Input Summary</div>
            <div style="color: #999; font-size: 0.8rem; font-family: 'Courier New', monospace; margin-top: 0.3rem; line-height: 1.6;">
                SIG: {signal_strength} &nbsp;\u2502&nbsp; RSK: {risk_score} &nbsp;\u2502&nbsp; CNF: {confidence_score:.2f}<br>
                VOL: {volatility} &nbsp;\u2502&nbsp; POL: {policy_threshold} &nbsp;\u2502&nbsp; ESC: {escalation_threshold}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Policy profile display
    active_profile = POLICY_PROFILES.get(
        st.session_state.policy_profile, POLICY_PROFILES["Balanced"]
    )
    render_policy_profile_card(active_profile)

# ===================== RIGHT PANEL: Decision Output ========================
with col_decision:
    st.markdown("### \u27d0 Decision Output")
    render_decision_badge(current_result)
    render_rationale(current_result)
    render_ledger_type(current_result)

    # HOLD status card
    render_hold_status_card(st.session_state.hold_state)

    # Transition indicator
    render_transition_indicator(st.session_state.hold_state.last_transition)


# ---------------------------------------------------------------------------
# Time-Series Charts
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown("### \u25c8 Signal History")
chart_data = st.session_state.ts_buffer.to_chart_data()
render_time_series_charts(
    chart_data,
    policy_threshold=policy_threshold,
    escalation_threshold=escalation_threshold,
)


# ---------------------------------------------------------------------------
# Bottom: Ledger Tabs (Audit Ledger + Silence Ledger)
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown("### \u25c8 Governance Ledgers")

tab_audit, tab_silence = st.tabs(["Audit Ledger", "Silence Ledger"])

with tab_audit:
    if st.session_state.ledger:
        df = pd.DataFrame(st.session_state.ledger)
        df_display = df.iloc[::-1].reset_index(drop=True)

        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Cycle": st.column_config.NumberColumn("Cycle", width="small"),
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
                "Policy": st.column_config.TextColumn("Policy", width="small"),
                "Transition": st.column_config.TextColumn("Transition", width="small"),
            },
        )

        # CSV export
        csv_buffer = io.StringIO()
        writer = csv.DictWriter(csv_buffer, fieldnames=st.session_state.ledger[0].keys())
        writer.writeheader()
        writer.writerows(st.session_state.ledger)
        csv_data = csv_buffer.getvalue()

        st.download_button(
            label="\u2916 Export Audit Ledger to CSV",
            data=csv_data,
            file_name=f"trust_os_audit_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.csv",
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

with tab_silence:
    silence_entries = st.session_state.silence_ledger.entries
    if silence_entries:
        df_silence = pd.DataFrame(silence_entries)
        df_silence_display = df_silence.iloc[::-1].reset_index(drop=True)

        st.dataframe(
            df_silence_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Cycle": st.column_config.NumberColumn("Cycle", width="small"),
                "Timestamp": st.column_config.TextColumn("Time", width="small"),
                "Risk": st.column_config.NumberColumn("Risk", width="small"),
                "Confidence": st.column_config.TextColumn("Conf.", width="small"),
                "Volatility": st.column_config.NumberColumn("Vol.", width="small"),
                "HOLD Reason": st.column_config.TextColumn("HOLD Reason", width="large"),
                "Next Review": st.column_config.TextColumn("Next Review", width="small"),
                "Risk Trend": st.column_config.TextColumn("Risk Trend", width="small"),
                "Conf. Trend": st.column_config.TextColumn("Conf. Trend", width="small"),
                "Vol. Trend": st.column_config.TextColumn("Vol. Trend", width="small"),
                "Monitoring": st.column_config.TextColumn("Monitoring", width="medium"),
            },
        )

        # CSV export for silence ledger
        csv_buf = io.StringIO()
        writer = csv.DictWriter(csv_buf, fieldnames=silence_entries[0].keys())
        writer.writeheader()
        writer.writerows(silence_entries)

        st.download_button(
            label="\u2916 Export Silence Ledger to CSV",
            data=csv_buf.getvalue(),
            file_name=f"trust_os_silence_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )

        st.markdown(
            f'<div style="color: #555; font-size: 0.8rem; margin-top: 0.3rem;">'
            f"{len(silence_entries)} HOLD decision(s) recorded in silence ledger</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="color: #555; font-style: italic; padding: 1rem;">'
            "No HOLD decisions recorded yet. The silence ledger tracks non-action decisions.</div>",
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Auto simulation loop
# ---------------------------------------------------------------------------
if st.session_state.auto_sim_enabled:
    speed_map = {"1s": 1, "3s": 3, "5s": 5}
    interval = speed_map.get(st.session_state.auto_sim_speed, 1)
    scenario = SCENARIOS.get(
        st.session_state.auto_sim_scenario, SCENARIOS["Normal Drift"]
    )

    # Generate next state
    new_risk, new_vol, new_conf, new_sig = generate_next_state(
        current_risk=st.session_state.slider_risk,
        current_volatility=st.session_state.slider_volatility,
        current_confidence=st.session_state.slider_confidence,
        current_signal=st.session_state.slider_signal,
        scenario=scenario,
    )

    # Store pending values for next rerun (applied before widgets render)
    st.session_state["_auto_sim_pending"] = {
        "risk": new_risk,
        "volatility": new_vol,
        "confidence": new_conf,
        "signal": new_sig,
    }

    # Evaluate with new values
    profile = POLICY_PROFILES.get(
        st.session_state.policy_profile, POLICY_PROFILES["Balanced"]
    )
    auto_inputs = SignalInputs(
        signal_strength=new_sig,
        risk_score=new_risk,
        confidence_score=new_conf,
        volatility=new_vol,
        policy_threshold=st.session_state.slider_policy,
        escalation_threshold=st.session_state.slider_escalation,
    )
    auto_result = evaluate(auto_inputs, confidence_required=profile.confidence_required)

    # Record
    record_evaluation(
        auto_result,
        sig=new_sig,
        rsk=new_risk,
        conf=new_conf,
        vol=new_vol,
    )

    time.sleep(interval)
    st.rerun()


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #444; font-size: 0.8rem; padding: 1rem 0;">
        <strong style="color: #c9a227;">Trust OS</strong> governs when systems should act, and when they should wait.<br>
        <span style="color: #555;">v0.2 \u2014 Governance Kernel with Time-Series Simulation</span>
    </div>
    """,
    unsafe_allow_html=True,
)
