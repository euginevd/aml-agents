# 0107. Workflow

**Status:** Accepted, 25 December 2026

Replaces [0012](archive/0012-step-functions.md), [0025](archive/0025-intake.md), [0045](archive/0045-contract-details.md), [0055](archive/0055-workflow-shape.md), [0082](archive/0082-replay-timeouts-and-token-count.md) and [0085](archive/0085-intake-edge-cases.md).

## Context

Each alert needs parallel steps, a bounded loop, retries and a wait for a person that can last days.

## Risks

An alert is lost, worked twice or fails silently while its reporting deadline runs.

## Decision

AWS Step Functions runs the workflow. The case system raises an event when an alert is assigned, and EventBridge starts one run for it.

- **Set formats:** handoffs follow JSON schemas. A factual sentence in a draft must cite a finding.
- **Failures:** when an agent step fails, the alert goes to the analyst by the manual path, with a banner.
- **One run per alert:** intake claims the alert, and a repeated event ends at once. A claim lapses two days after the deadline.
- **Replays:** a failed run is redriven, never started again as a new one.
- **Failed intake:** it has no manual path, so it fails the run and raises an alarm.
- **Waiting:** the analyst's wait ends a day after the deadline, and is always at least a day. A late alert still gets the agents.
- **Agent calls:** the workflow waits 840 seconds and sends once. A read timeout isn't retried, and a failed answer still counts towards the token budget.

## Rationale

- The order is fixed, with an audit trail for each alert.
- There's no polling to load the case system.
- A redrive keeps the run's name, so the one-run rule holds with no new code.

## Implications

- The state holds only IDs, scope and counters. Documents live in the run bucket.
- A run can be redriven for 14 days. After that, the analyst works the alert by hand.
- The timeout and the redrive haven't been tried on AWS.

## Review

Look at this again after the first runs on AWS.

The steps are in [Application](../spec/application.md), and replays are in the [runbook](../runbooks/replay-alerts.md).
