# Trust OS Simulator v0.1

> **Trust OS governs when systems should act, and when they should wait.**

## What is Trust OS?

Trust OS is a governance framework for complex systems. Unlike conventional automation that treats action as the default response to every signal, Trust OS introduces **governed restraint** — a decision architecture where observation precedes action, deliberation precedes intervention, and non-action is a first-class outcome.

Trust OS is not an operating system in the traditional sense. It is a **governance kernel** — a set of principles, rules, and audit mechanisms that determine whether a system should:

- **HOLD** — continue observing; waiting is the accountable choice
- **ACT** — intervene with justified confidence
- **ESCALATE** — defer to human review or higher-order governance

## What does this simulator demonstrate?

This simulator is a reference implementation of the Trust OS decision kernel. It models how a governance system processes incoming signals through deliberation before arriving at a decision.

The simulator allows you to:

1. **Adjust signal inputs** — risk, confidence, volatility, and policy thresholds
2. **Observe deliberation** — see how the system classifies the observation state, computes consensus, and validates against policy
3. **View the decision** — a governed outcome of HOLD, ACT, or ESCALATE with a rationale
4. **Review the audit ledger** — a chronological log of every evaluation, including non-actions

## Why HOLD matters

In most automated systems, the absence of action is invisible. There is no log entry for "we chose not to act." There is no rationale for restraint. There is no accountability for waiting.

Trust OS makes **HOLD a governed state**:

- HOLD is logged with a timestamp and rationale
- HOLD is justified against the same criteria as ACT
- HOLD is not a failure state — it is a deliberate governance outcome
- HOLD creates an audit trail that proves accountable waiting

This is critical for domains where premature intervention carries real cost — AI governance, infrastructure management, financial systems, supply chains, and climate response.

## How this differs from action-first automation

| Conventional Automation | Trust OS |
|---|---|
| Action is the default | Observation is the default |
| Silence is invisible | Silence is logged and justified |
| Thresholds trigger action | Thresholds gate intervention |
| No rationale for inaction | Every outcome has a rationale |
| Audit logs track actions only | Audit ledger tracks all decisions |

## Running the simulator

### Prerequisites

- Python 3.9+
- Streamlit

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
├── app.py                    # Streamlit UI application
├── core/
│   ├── __init__.py
│   ├── decision_engine.py    # Core governance kernel logic
│   ├── rationale.py          # Rationale generation
│   └── presets.py            # Preset signal configurations
├── data/
│   └── ledger.csv            # Exported audit ledger data
├── assets/
│   └── styles.css            # Custom styling
└── README.md
```

## Presets

The simulator includes three preset configurations:

| Preset | Risk | Confidence | Volatility | Expected Outcome |
|---|---|---|---|---|
| Normal | 25 | 0.65 | 20 | HOLD |
| Uncertain | 55 | 0.45 | 75 | HOLD |
| Crisis | 88 | 0.82 | 50 | ESCALATE |

## Decision Logic

The kernel evaluates in order:

1. **ESCALATE** — if risk exceeds the escalation threshold, is critically elevated (>90), or high risk combines with extreme volatility
2. **ACT** — if risk exceeds the policy threshold, confidence is sufficient (≥0.75), and volatility is manageable (<70)
3. **HOLD** — the governed default when conditions do not justify intervention

## Future Extensions

This v0.1 is structured to support future development including:

- Multiple agents and consensus protocols
- Time-series simulation
- Intervention cost modeling
- Silence duration tracking
- Domain-specific policy packs (AI governance, infrastructure, supply chain, climate, finance)

## License

This is a reference implementation for demonstration purposes.
