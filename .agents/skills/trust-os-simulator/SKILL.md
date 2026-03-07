# Trust OS Simulator

## Overview
A Streamlit-based governance kernel simulator that demonstrates Trust OS decision logic: HOLD, ACT, ESCALATE.
This is a **research model**, not a generic dashboard. It implements governed intervention, accountable restraint, and legible waiting.

## Running the App
```bash
pip install streamlit pandas altair
streamlit run app.py --server.port 8501 --server.headless true
```
The app runs at http://localhost:8501

## Project Structure
- `app.py` — Main Streamlit application (all UI wiring, session state management)
- `core/decision_engine.py` — HOLD/ACT/ESCALATE decision rules
- `core/rationale.py` — Rationale text generation (takes `confidence_required` parameter)
- `core/policy_profiles.py` — Conservative/Balanced/Aggressive profiles
- `core/scenario_generator.py` — Normal Drift / Uncertain Drift / Crisis Emergence
- `core/hold_tracker.py` — HOLD duration, adaptive re-evaluation cadence
- `core/presets.py` — Signal presets (Normal, Uncertain, Crisis)
- `simulation/time_series.py` — Rolling 50-cycle history buffers
- `simulation/trend_detection.py` — Trend detection (rising/falling/stable/spike with >15.0 threshold)
- `ledger/silence_ledger.py` — HOLD-only ledger entries
- `ui/charts.py` — Altair charts (risk/conf/vol over time, decision state, consensus vs thresholds)
- `ui/decision_panel.py` — Decision badge and rationale rendering
- `ui/status_cards.py` — HOLD status card, policy profile card
- `assets/styles.css` — Theme reference (styles injected inline by app.py)

## Key Technical Patterns

### Streamlit Session State
- Slider values are bound to `st.session_state` keys: `slider_risk`, `slider_volatility`, `slider_confidence`, `slider_signal`
- **Pending values pattern**: Auto-sim and manual step store next-cycle values in `st.session_state["_pending_signals"]` which are applied BEFORE widgets render on the next rerun. This avoids Streamlit's restriction on modifying widget-bound session state after widget instantiation.
- Do NOT modify `slider_*` keys directly during a rerun after widgets have been created.

### Decision Engine
- ESCALATE: risk >= escalation_threshold OR (risk > 75 AND volatility > 80)
- ACT: risk >= policy_threshold AND confidence >= confidence_required AND volatility < 70
- HOLD: otherwise (first-class governance state, not a fallback)
- `confidence_required` is threaded from policy profiles through decision engine and rationale generation

### Adaptive Re-evaluation Cadence
- 1st HOLD: review next cycle
- HOLD cycles 2-3: review after 2 cycles
- HOLD cycles 4+: review after 3 cycles

## Testing
1. Start the app with `streamlit run app.py`
2. Click Evaluate to get first HOLD decision
3. Click Step to advance single cycles with drift
4. Select Crisis preset + Aggressive profile to trigger ESCALATE
5. Enable Auto Simulation with Crisis Emergence scenario to test continuous operation
6. Check Silence Ledger tab for HOLD-only entries with trend columns
7. Look for "spike" labels in trend columns after rapid signal changes

## Common Issues
- If port 8501 is in use: `fuser -k 8501/tcp` then restart
- The app has no CI configured; lint/test is manual
- Base branch is `init` (not `main`)
