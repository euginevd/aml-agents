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

## Tripwires

Six limits from spec Operations 7.4 ([decision 0120](../decisions/0120-monitoring-and-cost.md)). A monitor with no model checks them every hour (quality and cost once a day) and, for each one crossed, publishes an incident record to the alarms topic, which pages on-call in prod. The record holds the tripwire, severity, first move and runbook. The monitor can't change anything, so a person takes the first move. The limits are `tripwire_*` number flags in `flags/definitions.yaml`, so changing one is a release.

| Tripwire | Trips when | Severity and first move | Runbook |
| --- | --- | --- | --- |
| Setup drift | The deployed setup hash differs from the release record | 2: turn off the affected agent until reviewed | [Turn off one agent](turn-off-one-agent.md), then [Roll back](roll-back.md) |
| Tipping off | Any draft flagged for tipping off, by the Checker or the online tipping-off judge | 1: kill switch on; tell compliance and security | [Suspected tipping off](suspected-tipping-off.md), [Kill switch](kill-switch.md) |
| Injection signs | 3 or more Cedar denials in an hour, or an agent's guardrail blocks above twice their 7-day share | 2: turn off the affected agent; review its drafts | [Suspected prompt injection](suspected-prompt-injection.md) |
| Missed suspicion | An analyst lodges an SMR on an alert the agents recommended closing | 2: `rollout_stage` back to `shadow` | Below |
| Quality drift | Analyst agreement with the recommendations below 90% over 7 days | 4: `rollout_stage` back one stage | Below |
| Cost | Cost per alert above A$1.50 over a day, or spend past 80% of US$10,000 before the 20th. Prod's budget is A$10,000, so the landing zone's own budget alerts go off first (decision 0104) | 4: tell the product owner; review `haiku_closures` and the alert-type flags | Below |

For the three flag moves: raise a pull request that changes the flag for that environment in `flags/definitions.yaml`, run `just generate`, and have the flag's owner approve it (compliance for `rollout_stage`, the product owner for the rest). The pipeline deploys it through AppConfig. Confirm in the next run's case packages, and record the incident in the monthly model risk report.

## Drills and exercises

| Page | What it is |
| --- | --- |
| [Drill records](../drills/README.md) | The record format, and one record per drilled runbook: [kill switch](../drills/kill-switch.md), [suspected tipping off](../drills/suspected-tipping-off.md) |
| [Tabletop: a draft that tips off a customer](tabletop-tipping-off.md) | A 90-minute discussion exercise for the tipping-off runbook |

Severity and first moves are in spec Operations 3. Any of these can be run by the on-call engineer; the ones that change behaviour in prod need the product owner's approval on the pull request, or the incident lead's in an emergency.
