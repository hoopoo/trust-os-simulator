# Testing Trust OS Simulator

## Overview
The Trust OS Simulator is a Streamlit app (`app.py`) that demonstrates governance kernel logic for HOLD/ACT/ESCALATE decisions. Testing involves verifying interactive UI controls, time-series charts, ledger data, and auto-simulation modes.

## Setup

### Dependencies
```bash
pip install streamlit pandas altair
```

### Running the App
```bash
cd /home/ubuntu/repos/trust-os-simulator
streamlit run app.py --server.port 8501 --server.headless true &
```
Wait ~5 seconds for startup, then navigate to `http://localhost:8501`.

### No Auth Required
The app has no authentication. Just navigate to the URL.

## Key Testing Areas

### 1. HOLD Status Card
- Click "Evaluate" with default sliders (risk=50, confidence=0.50) to get a HOLD decision
- Verify the HOLD Status card shows: cycles count, duration, next review cycle, re-evaluation window
- Adaptive cadence: 1st HOLD = next cycle review, 2-3 HOLDs = 2 cycle interval, 4+ HOLDs = 3 cycle interval
- **Known pitfall**: Streamlit markdown parser is sensitive to blank lines in HTML strings. If the status card renders as raw HTML/code, check for empty conditional strings creating blank lines in f-strings. Build HTML rows in a list and join them instead.

### 2. Manual Step Button
- The "Step" button advances one simulation cycle using the current scenario's drift logic
- Sliders should update with new values after each step
- **Known pitfall**: Streamlit doesn't allow modifying widget-bound session state keys after widgets render. The app uses a `_manual_step_pending` pattern to store values and apply them BEFORE widgets on the next rerun (top of script).

### 3. Transition Tracking
- Build up HOLD cycles (click Evaluate or Step multiple times with low risk)
- Then switch to Crisis preset and click Evaluate to trigger ESCALATE
- Verify "HOLD -> ESCALATE" appears in both the status card and standalone transition indicator
- HOLD cycles should reset to 0 after a non-HOLD decision

### 4. Policy Profiles
- Switch between Conservative/Balanced/Aggressive in the dropdown
- Conservative: threshold=70, escalation=90, confidence=0.85
- Balanced: threshold=60, escalation=85, confidence=0.75
- Aggressive: threshold=45, escalation=75, confidence=0.60
- Verify the rationale text uses the correct confidence_required value (not hardcoded)

### 5. Silence Ledger
- Click the "Silence Ledger" tab in Governance Ledgers
- Should only contain HOLD decisions (no ACT or ESCALATE entries)
- Verify columns: Cycle, Time, Risk, Conf, Vol, HOLD Reason, Next Review, Risk Trend, Conf Trend, Vol Trend, Monitoring
- Trend values should be: rising, falling, stable, or spike

### 6. Consensus vs Thresholds Chart
- After a few evaluations, scroll to Signal History section
- Below the 4 main charts, verify the "Consensus Score vs Policy & Escalation Thresholds" chart renders
- Should show 3 lines with legend: Consensus, Policy Threshold, Escalation Threshold

### 7. Auto-Simulation
- Enable the "Auto Simulation" toggle
- Select scenario (Normal Drift / Uncertain Drift / Crisis Emergence)
- Set speed to 1s for fast testing
- Let it run 10-50 cycles and verify no crashes
- Crisis Emergence should drive risk/volatility toward 100 and produce ESCALATE decisions
- **Known pitfall**: Auto-sim uses `_auto_sim_pending` pattern similar to manual step to avoid session state conflicts

## Common Issues

### Streamlit Session State Errors
If you see `StreamlitAPIException: st.session_state.slider_X cannot be set by st.session_state`, this means code is trying to modify widget-bound keys after widget creation. The fix is the "pending values" pattern: store values in a temp dict, pop and apply at script start before widgets render.

### HTML Rendering as Code
If `st.markdown(..., unsafe_allow_html=True)` renders raw HTML instead of styled content, check for blank lines in the HTML string. Streamlit's markdown parser treats blank lines as paragraph breaks which can escape the HTML context.

### Chart Not Rendering
Charts require at least 1 data point in the time-series buffer. The "No simulation data yet" message appears until the first evaluation.

## Devin Secrets Needed
None - this app requires no authentication or API keys.
