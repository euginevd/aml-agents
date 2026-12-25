# 0120. Monitoring and cost

**Status:** Accepted, 25 December 2026

Replaces [0022](archive/0022-cost.md), [0065](archive/0065-monitoring.md), [0075](archive/0075-observability.md), [0098](archive/0098-tripwires.md) and [0104](archive/0104-prod-budget.md).

## Context

A looping agent can spend quickly, and quality can slip slowly. Alarms alone didn't say how serious something was or what to do first.

## Risks

A tipping off, a missed suspicion or runaway spending goes unnoticed.

## Decision

- **Budget:** prod has A$10,000 a month. Dev and test have US$2,000 each.
- **For each alert:** a token budget and a hard cap. An agent stops at its cap and keeps what it found, marked incomplete.
- **Metrics:** the workflow writes them, with one dashboard for each environment.
- **Traces:** OpenTelemetry records every model and tool call.
- **Tripwires:** an hourly job checks six signals: setup changes, tipping off, signs of injection, missed suspicion, quality and cost. Each trip has a severity and a first move, and pages on-call in prod.

## Rationale

- The monitor is plain code with no model, so it can't be fooled or run up cost.
- One trace serves both live evaluation and the on-call engineer.

## Alternatives

- **CloudWatch alarms alone:** they can't carry a severity and first move, or read costs.
- **A model to write the incident note:** a template does the job with less risk.

## Implications

- **The pilot may not fit the budget.** At an estimated A$1 to A$2 an alert, 300 a day costs about A$9,000 to A$18,000 a month. Shadow measures the real cost.
- **The cost tripwire is set too high.** It still uses US$10,000, and changing it needs a new signed release. Until then, the landing zone's alerts at 80% and 100% cover it.
- Traces hold customer data in prod.
- A tripwire pages again until it's fixed.

## Review

Look at this again when shadow shows the real cost of an alert.

The signals are in [Operations](../spec/operations.md).
