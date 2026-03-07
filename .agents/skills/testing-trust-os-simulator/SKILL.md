# Testing Trust OS Simulator

## Overview
The Trust OS Simulator is a Streamlit app that demonstrates governance kernel logic (HOLD/ACT/ESCALATE decisions). Testing involves verifying interactive UI controls, decision engine logic, time-series charts, auto-simulation, and dual ledgers.

## Local Setup
```bash
cd /home/ubuntu/repos/trust-os-simulator
pip install streamlit pandas
streamlit run app.py --server.port 8501 --server.headless true
```
App runs at http://localhost:8501. No authentication required.

## Key Test Flows

### 1. Basic Evaluate Flow
- Load app, verify default state: HOLD badge (gold), HOLD cycles=0, Duration=0s
- Click "Evaluate" button
- Verify: HOLD cycles increments to 1, Audit Ledger gets 1 entry, Silence Ledger gets 1 HOLD entry

### 2. Policy Profile Verification
- Switch between Conservative/Balanced/Aggressive profiles
- Verify thresholds update: Conservative (70/90/0.85), Balanced (60/85/0.75), Aggressive (45/75/0.60)
- **Critical:** Verify rationale text shows correct `(required: X.XX)` matching the active profile's confidence_required
- This was a bug area - hardcoded confidence thresholds in rationale generation

### 3. Decision Triggers
- Use Crisis preset (Risk=88, Confidence=0.82, Volatility=50) to trigger ESCALATE
- Verify HOLD cycles reset to 0 when non-HOLD decision occurs
- Check that Silence Ledger does NOT record non-HOLD decisions

### 4. Auto-Simulation
- Toggle "Enable" to start auto-sim
- Change Scenario dropdown (Normal Drift / Uncertain Drift / Crisis Emergence)
- Let run 15-20 seconds, verify charts populate and ledgers grow
- **Known issue area:** Streamlit prohibits modifying widget-bound session_state keys after widgets render. The fix uses a "pending values" pattern (`_auto_sim_pending` dict applied before widget rendering). If auto-sim crashes with `StreamlitAPIException`, check this pattern in app.py lines 273-280.

### 5. Ledger Verification
- Audit Ledger tab: Should have entries for ALL decisions (HOLD/ACT/ESCALATE)
- Silence Ledger tab: Should ONLY have HOLD entries with trend columns (Risk Trend, Conf. Trend, Vol. Trend)
- Both should have CSV export buttons

## Streamlit-Specific Testing Notes

### Session State Gotchas
- Streamlit reruns the entire script on every interaction
- Widget-bound session_state keys (e.g., `slider_risk`) cannot be modified after the widget is instantiated
- Workaround: Store pending values in a temporary key, apply them BEFORE widget rendering on next rerun
- If you see `StreamlitAPIException: st.session_state.X cannot be modified after the widget with key X is instantiated`, this pattern needs fixing

### Dropdown Interactions
- Streamlit dropdowns may not respond to devinid clicks; use coordinate-based clicks as fallback
- Speed/Scenario dropdowns are disabled when auto-sim is OFF; enable auto-sim first

### Auto-Sim Timing
- Auto-sim uses `time.sleep()` + `st.rerun()` so the page refreshes every interval
- Wait at least 15s after enabling to accumulate meaningful data
- Crisis Emergence will drive risk/volatility to 100 (capped) - this is expected behavior

## No CI Configuration
This repo has no CI/CD pipeline. Testing is manual browser-based only.

## Devin Secrets Needed
None - the app requires no authentication or API keys.
