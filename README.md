# Trust OS Simulator v0.2

> **Trust OS governs when systems should act, and when they should wait.**

## What is Trust OS?

Trust OS is a governance framework for complex systems. Unlike conventional automation that treats action as the default response to every signal, Trust OS introduces **governed restraint** — a decision architecture where observation precedes action, deliberation precedes intervention, and non-action is a first-class outcome.

Trust OS is not an operating system in the traditional sense. It is a **governance kernel** — a set of principles, rules, and audit mechanisms that determine whether a system should:

- **HOLD** — continue observing; waiting is the accountable choice
- **ACT** — intervene with justified confidence
- **ESCALATE** — defer to human review or higher-order governance

## What does this simulator demonstrate?

This simulator is a reference implementation of the Trust OS decision kernel. It models how a governance system processes incoming signals through deliberation before arriving at a decision.

### v0.2 Capabilities

1. **HOLD Duration Tracking** — Track consecutive HOLD cycles, cycle-based duration, re-evaluation cadence (adaptive review intervals), and next review cycle
2. **Time-Series Simulation** — Rolling 50-cycle history buffers with line charts for risk, confidence, volatility, decision state, and consensus score vs policy/escalation thresholds
3. **Auto Simulation Mode** — Continuous evaluation with selectable scenarios (Normal Drift, Uncertain Drift, Crisis Emergence) at configurable speeds, plus a Manual Step button for single-cycle advance
4. **Policy Profiles** — Selectable governance postures (Conservative, Balanced, Aggressive) that modify thresholds and decision behavior
5. **Silence Ledger** — Dedicated audit trail for HOLD decisions with trend detection (rising/falling/stable/spike), next review cycle, and monitoring recommendations
6. **Transition Tracking** — Track decision transitions between cycles (HOLD → ACT, ACT → HOLD, HOLD → ESCALATE, etc.) with display in the decision panel and audit ledger

### Core Features (from v0.1)

- **Adjust signal inputs** — risk, confidence, volatility, and policy thresholds
- **Observe deliberation** — see how the system classifies the observation state, computes consensus, and validates against policy
- **View the decision** — a governed outcome of HOLD, ACT, or ESCALATE with a rationale
- **Review the audit ledger** — a chronological log of every evaluation, including non-actions
- **Preset configurations** — Normal, Uncertain, Crisis scenarios
- **CSV export** — Export both audit and silence ledgers

## Why HOLD matters

In most automated systems, the absence of action is invisible. There is no log entry for "we chose not to act." There is no rationale for restraint. There is no accountability for waiting.

Trust OS makes **HOLD a governed state**:

- HOLD is logged with a timestamp and rationale
- HOLD is justified against the same criteria as ACT
- HOLD is not a failure state — it is a deliberate governance outcome
- HOLD creates an audit trail that proves accountable waiting
- HOLD duration is tracked and displayed in real-time
- HOLD decisions are recorded in a dedicated silence ledger with trend analysis

This is critical for domains where premature intervention carries real cost — AI governance, infrastructure management, financial systems, supply chains, and climate response.

## How this differs from action-first automation

| Conventional Automation | Trust OS |
|---|---|
| Action is the default | Observation is the default |
| Silence is invisible | Silence is logged and justified |
| Thresholds trigger action | Thresholds gate intervention |
| No rationale for inaction | Every outcome has a rationale |
| Audit logs track actions only | Audit ledger tracks all decisions |
| One-size-fits-all policy | Configurable governance profiles |

## Running the simulator

### Prerequisites

- Python 3.9+
- Streamlit
- Pandas

### Install

```bash
pip install streamlit pandas
```

### Run

```bash
streamlit run app.py
```

The simulator will open in your browser at `http://localhost:8501`.

## Project Structure

```
trust-os-simulator/
├── app.py                         # Streamlit UI application (v0.2)
├── core/
│   ├── __init__.py
│   ├── decision_engine.py         # Core governance kernel logic
│   ├── rationale.py               # Rationale generation
│   ├── presets.py                 # Preset signal configurations
│   ├── hold_tracker.py            # HOLD duration tracking
│   ├── policy_profiles.py         # Governance policy profiles
│   └── scenario_generator.py      # Auto-simulation drift scenarios
├── simulation/
│   ├── __init__.py
│   ├── time_series.py             # Rolling time-series buffer
│   └── trend_detection.py         # Signal trend analysis
├── ledger/
│   ├── __init__.py
│   ├── audit_ledger.py            # Full audit ledger
│   └── silence_ledger.py          # HOLD-only silence ledger
├── ui/
│   ├── __init__.py
│   ├── decision_panel.py          # Decision badge and status UI
│   ├── charts.py                  # Time-series chart rendering
│   ├── controls.py                # Reusable UI controls
│   └── status_cards.py            # HOLD status, policy profile, transition cards
├── assets/
│   └── styles.css                 # Custom styling
└── README.md
```

## Policy Profiles

| Profile | Policy Threshold | Escalation Threshold | Confidence Required | Behavior |
|---|---|---|---|---|
| Conservative | 70 | 90 | 0.85 | HOLD frequently, rare intervention |
| Balanced | 60 | 85 | 0.75 | Moderate HOLD/ACT balance |
| Aggressive | 45 | 75 | 0.60 | More ACT, earlier ESCALATE |

## Simulation Scenarios

| Scenario | Risk Drift | Volatility Drift | Confidence Drift | Expected Behavior |
|---|---|---|---|---|
| Normal Drift | -2 to +2 | -3 to +3 | -0.05 to +0.05 | Mostly HOLD |
| Uncertain Drift | -5 to +5 | -10 to +10 | -0.1 to +0.1 | HOLD dominant, occasionally ACT |
| Crisis Emergence | +3 to +8 | +2 to +6 | -0.05 to +0.05 | ACT and ESCALATE |

## Signal Presets

| Preset | Risk | Confidence | Volatility | Expected Outcome |
|---|---|---|---|---|
| Normal | 25 | 0.65 | 20 | HOLD |
| Uncertain | 55 | 0.45 | 75 | HOLD |
| Crisis | 88 | 0.82 | 50 | ESCALATE |

## Decision Logic

The kernel evaluates in order:

1. **ESCALATE** — if risk exceeds the escalation threshold, or high risk (>75) combines with extreme volatility (>80)
2. **ACT** — if risk exceeds the policy threshold, confidence meets the profile requirement, and volatility is manageable (<70)
3. **HOLD** — the governed default when conditions do not justify intervention

## Re-evaluation Cadence

When the system remains in HOLD, the review interval adapts based on how long the HOLD streak has lasted:

| HOLD Streak | Next Review |
|---|---|
| 1st HOLD | Next cycle (+1) |
| 2nd–3rd HOLD | After 2 cycles (+2) |
| 4th+ HOLD | After 3 cycles (+3) |

This models increasing confidence in the HOLD decision over time — if conditions haven't changed enough to trigger intervention after several cycles, the system gradually extends review intervals.

## Trend Detection

The Silence Ledger tracks signal trends using a 5-cycle rolling window:

| Trend | Meaning |
|---|---|
| rising | Values increasing over recent cycles |
| falling | Values decreasing over recent cycles |
| stable | No significant change |
| spike | Sudden large deviation from recent average |

## Future Extensions

This v0.2 is structured to support future development including:

- Multiple agents and consensus protocols
- Intervention cost modeling
- Domain-specific policy packs (AI governance, infrastructure, supply chain, climate, finance)

## License

This is a reference implementation for demonstration purposes.
