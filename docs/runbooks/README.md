# Runbooks

One page each, all on [the template](template.md) (spec Operations 6). Commands assume the environment's read-only role unless a step says break-glass; changes go through the pipeline.

| Runbook | Use when |
| --- | --- |
| [Kill switch](kill-switch.md) | The agents must stop now, in one environment |
| [Turn off one agent](turn-off-one-agent.md) | One agent misbehaves and the rest are fine |
| [Roll back](roll-back.md) | A release, prompt or model version made things worse |
| [Replay alerts](replay-alerts.md) | Alerts missed the agents during an outage |
| [Suspected prompt injection](suspected-prompt-injection.md) | Planted text may have changed an output, or a tool denial or guardrail spike alarm fired |
| [Suspected tipping off or data leak](suspected-tipping-off.md) | Text that could alert a customer, or customer data, may have left the case system |
| [Fail over to Melbourne](fail-over-to-melbourne.md) | Sydney is down for longer than the agents can wait |
| [Rotate or revoke agent credentials](rotate-credentials.md) | An agent's identity may be compromised |
| [Rebuild the knowledge base](rebuild-knowledge-base.md) | Retrieval returns stale or wrong guidance |
| [AWS exit plan](aws-exit.md) | AWS is down past the recovery time, its terms change, or the bank leaves it (CPS 230, spec Operations 5.1) |

## Drills and exercises

| Page | What it is |
| --- | --- |
| [Drill records](../drills/README.md) | The record format, and one record per drilled runbook: [kill switch](../drills/kill-switch.md), [suspected tipping off](../drills/suspected-tipping-off.md) |
| [Tabletop: a draft that tips off a customer](tabletop-tipping-off.md) | A 90-minute discussion exercise for the tipping-off runbook |

Severity and first moves are in spec Operations 3. Any of these can be run by the on-call engineer; the ones that change behaviour in prod need the product owner's approval on the pull request, or the incident lead's in an emergency.
