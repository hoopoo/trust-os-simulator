# Trust OS

> **Trust OS governs when systems should act, and when they should wait.**

## Repository Structure

```
trust-os/
├── README.md              # This file
├── specification.md       # Trust OS Specification v0.1
├── simulator/             # Interactive governance simulator (Streamlit app)
│   ├── app.py
│   ├── core/
│   ├── simulation/
│   ├── ledger/
│   └── ui/
├── diagrams/              # Architectural diagrams
└── examples/              # Example configurations and walkthroughs
```

- **[Specification](specification.md)** - Trust OS Specification v0.1: A Governance Protocol for Automated Decision Systems
- **[Live Simulator](https://trust-os-simulator.streamlit.app/)** - Interactive demo deployed on Streamlit Community Cloud
- **[Diagrams](diagrams/)** - Architectural diagrams (Silence Architecture, Canonical Architecture, Intervention Loop, System Overview)
- **[Examples](examples/)** - Example configurations and domain-specific walkthroughs

---

## What is Trust OS?

Trust OS is a governance framework for complex systems. Unlike conventional automation that treats action as the default response to every signal, Trust OS introduces **governed restraint** — a decision architecture where observation precedes action, deliberation precedes intervention, and non-action is a first-class outcome.

Trust OS is not an operating system in the traditional sense. It is a **governance kernel** — a set of principles, rules, and audit mechanisms that determine whether a system should:

- **HOLD** — continue observing; waiting is the accountable choice
- **ACT** — intervene with justified confidence
- **ESCALATE** — defer to human review or higher-order governance

## What does this simulator demonstrate?

This simulator is a reference implementation of the Trust OS decision kernel. It models how a governance system processes incoming signals through deliberation before arriving at a decision.

This is a **research model**, not a generic dashboard. It demonstrates:

- governed intervention
- accountable restraint
- legible waiting over time

---

## What changed from v0.1 to v0.2

v0.1 was a single-step governance demo — you adjusted sliders, pressed Evaluate, and saw a decision.

v0.2 transforms the simulator into a **time-based governance simulation environment**. Instead of evaluating one static state, v0.2 tracks how signals evolve over time and makes governed waiting observable across cycles.

### New in v0.2

| Feature | Purpose |
|---|---|
| **Time-based simulation** | Rolling 50-cycle history buffers track risk, confidence, volatility, consensus, and decision state over time |
| **Auto simulation mode** | Continuous evaluation with selectable scenarios (Normal Drift, Uncertain Drift, Crisis Emergence) at configurable speeds (1s / 3s / 5s) |
| **Manual step button** | Advance one simulation cycle at a time using the selected scenario's drift logic |
| **HOLD duration tracking** | Track consecutive HOLD cycles, cycle-based duration, and adaptive re-evaluation cadence |
| **Transition tracking** | Detect and display decision transitions (HOLD to ACT, ACT to HOLD, HOLD to ESCALATE, etc.) |
| **Policy profiles** | Selectable governance postures (Conservative, Balanced, Aggressive) that modify thresholds and decision behavior |
| **Silence Ledger** | Dedicated audit trail for HOLD decisions with trend detection and monitoring recommendations |
| **Signal history charts** | Line charts for risk, confidence, volatility, decision state, and consensus vs policy/escalation thresholds |
| **Spike trend detection** | Detect sudden large deviations in signal values alongside rising/falling/stable trends |
| **Monitoring recommendations** | Context-aware monitoring guidance based on observation state |

### Preserved from v0.1

- Interactive signal sliders (risk, confidence, volatility, policy/escalation thresholds)
- Preset configurations (Normal, Uncertain, Crisis)
- Decision engine with rationale generation
- Audit ledger with CSV export
- Dark cybernetic visual theme

---

## Why HOLD matters

In most automated systems, the absence of action is invisible. There is no log entry for "we chose not to act." There is no rationale for restraint. There is no accountability for waiting.

Trust OS makes **HOLD a governed state**:

- HOLD is logged with a timestamp and rationale
- HOLD is justified against the same criteria as ACT
- HOLD is not a failure state — it is a deliberate governance outcome
- HOLD creates an audit trail that proves accountable waiting
- HOLD duration is tracked in cycles with adaptive review intervals
- HOLD decisions are recorded in a dedicated Silence Ledger with trend analysis

This is critical for domains where premature intervention carries real cost — AI governance, infrastructure management, financial systems, supply chains, and climate response.

---

## The Silence Ledger

The Silence Ledger is a dedicated audit trail for non-action. It records every HOLD decision with:

- **Cycle and timestamp** — when the decision was made
- **Signal state** — risk, confidence, volatility at the time
- **Reason for HOLD** — the rationale explaining why intervention was not justified
- **Next review cycle** — when the system will re-evaluate, based on adaptive cadence
- **Signal trends** — whether risk, confidence, and volatility are rising, falling, stable, or spiking
- **Monitoring recommendation** — context-aware guidance (e.g., "Active monitoring required. Reduce evaluation interval.")

The Silence Ledger makes non-action auditable. It answers the question: *why did the system wait, and when will it look again?*

---

## Policy Profiles

Governance behavior depends on policy configuration. Different profiles modify thresholds and decision logic.

| Profile | Policy Threshold | Escalation Threshold | Confidence Required | Behavior |
|---|---|---|---|---|
| **Conservative** | 70 | 90 | 0.85 | HOLD frequently, rare intervention |
| **Balanced** | 60 | 85 | 0.75 | Moderate HOLD/ACT balance |
| **Aggressive** | 45 | 75 | 0.60 | More ACT, earlier ESCALATE |

Selecting a profile updates the policy and escalation thresholds. The rationale text reflects the active profile's confidence requirement.

---

## Re-evaluation Cadence

When the system remains in HOLD, the review interval adapts based on how long the HOLD streak has lasted:

| HOLD Streak | Next Review |
|---|---|
| 1st HOLD | Next cycle (+1) |
| 2nd-3rd HOLD | After 2 cycles (+2) |
| 4th+ HOLD | After 3 cycles (+3) |

This models increasing confidence in the HOLD decision over time — if conditions have not changed enough to trigger intervention after several cycles, the system gradually extends review intervals.

---

## Simulation Scenarios

| Scenario | Risk Drift | Volatility Drift | Confidence Drift | Expected Behavior |
|---|---|---|---|---|
| Normal Drift | -2 to +2 | -3 to +3 | -0.05 to +0.05 | Mostly HOLD |
| Uncertain Drift | -5 to +5 | -10 to +10 | -0.1 to +0.1 | HOLD dominant, occasionally ACT |
| Crisis Emergence | +3 to +8 | +2 to +6 | -0.05 to +0.05 | ACT and ESCALATE |

---

## Decision Logic

The kernel evaluates in order:

1. **ESCALATE** — if risk exceeds the escalation threshold, or high risk (>75) combines with extreme volatility (>80)
2. **ACT** — if risk exceeds the policy threshold, confidence meets the profile requirement, and volatility is manageable (<70)
3. **HOLD** — the governed default when conditions do not justify intervention

---

## How this differs from action-first automation

| Conventional Automation | Trust OS |
|---|---|
| Action is the default | Observation is the default |
| Silence is invisible | Silence is logged and justified |
| Thresholds trigger action | Thresholds gate intervention |
| No rationale for inaction | Every outcome has a rationale |
| Audit logs track actions only | Audit ledger tracks all decisions |
| One-size-fits-all policy | Configurable governance profiles |
| No review schedule for waiting | Adaptive re-evaluation cadence |

---

## Running the simulator

### Prerequisites

- Python 3.9+
- Streamlit
- Pandas

### Install

```bash
pip install -r requirements.txt
```

### Run

```bash
streamlit run app.py
```

The simulator will open in your browser at `http://localhost:8501`.

---

## Project Structure

```
trust-os/
├── README.md                          # This file
├── specification.md                   # Trust OS Specification v0.1
├── diagrams/                          # Architectural diagrams
├── examples/                          # Example configurations and walkthroughs
├── app.py                             # Streamlit simulator application (v0.2)
├── core/
│   ├── decision_engine.py             # Core governance kernel logic
│   ├── rationale.py                   # Rationale generation
│   ├── presets.py                     # Preset signal configurations
│   ├── hold_tracker.py                # HOLD duration and transition tracking
│   ├── policy_profiles.py             # Governance policy profiles
│   └── scenario_generator.py          # Auto-simulation drift scenarios
├── simulation/
│   ├── time_series.py                 # Rolling time-series buffer (50 cycles)
│   └── trend_detection.py             # Signal trend and spike detection
├── ledger/
│   └── silence_ledger.py              # HOLD-only silence ledger
├── ui/
│   ├── decision_panel.py              # Decision badge, rationale, deliberation UI
│   ├── charts.py                      # Time-series and consensus chart rendering
│   └── status_cards.py                # HOLD status, policy profile, transition cards
├── assets/
│   └── styles.css                     # Theme reference
└── requirements.txt
```

---

## Signal Presets

| Preset | Risk | Confidence | Volatility | Expected Outcome |
|---|---|---|---|---|
| Normal | 25 | 0.65 | 20 | HOLD |
| Uncertain | 55 | 0.45 | 75 | HOLD |
| Crisis | 88 | 0.82 | 50 | ESCALATE |

## Trend Detection

The Silence Ledger tracks signal trends using a 5-cycle rolling window:

| Trend | Meaning |
|---|---|
| rising | Values increasing over recent cycles |
| falling | Values decreasing over recent cycles |
| stable | No significant change |
| spike | Sudden large deviation from recent average (>15 units) |

---

## Future Extensions

This v0.2 is structured to support future development including:

- Multiple agents and consensus protocols
- Intervention cost modeling
- Domain-specific policy packs (AI governance, infrastructure, supply chain, climate, finance)

---

## License

This is a reference implementation for demonstration purposes.
