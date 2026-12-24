# Operations

Monitoring, incidents, cost, disaster recovery (DR) and the runbooks.

## 1. Ownership

| Role | Owns |
| --- | --- |
| Product owner (financial crime technology) | The app, its backlog and its budget |
| Model owner | Agent quality, evals and the monthly model risk report |
| Compliance officer | Use of the agents in the AML/CTF program |
| Platform team | Landing zone, AI gateway, shared tooling |
| On-call engineers | Incidents, business hours plus on-call; not a 24/7 critical service, since analysts can work manually |

## 2. Monitoring

One dashboard per environment, built on CloudWatch and AgentCore Observability, with logs to the bank's SIEM.

| Signal | Alarm when |
| --- | --- |
| Alerts waiting for agents | Any alert waits more than 15 minutes |
| Failed or incomplete runs | Above 5% in an hour |
| Guardrail blocks | A spike above the normal rate |
| Tool denials (Cedar) | Any, since they mean an agent tried to reach too far |
| Acceptance rate | Drops more than 10 points week on week |
| Cost per alert | Above budget, or any alert hits its cap |
| Setup drift | Any run whose setup hash, with the limits served now, doesn't match the release record's (decision 0087) |
| SMR deadline | An alert without a decision inside its escalation threshold, set by reporting urgency: 12 hours left on a 24-hour terrorism financing deadline (the case system's `terrorism_financing` flag), one business day left on a 3-business-day deadline, holidays excluded ([AUSTRAC](https://www.austrac.gov.au/amlctf-reform/reforms-guidance/amlctf-program-reform/reporting-austrac-reform); decisions 0084 and 0086) |

## 3. Incidents

| Severity | Example | First move |
| --- | --- | --- |
| 1 | Suspected tipping off or customer data leak | Kill switch on; compliance officer and security told at once; CPS 234 assessment for APRA notice within 72 hours |
| 2 | Injection changed an output, or wrong facts reached an analyst | Turn off the affected agent; review all drafts since the last good version |
| 3 | Agents down or slow | Analysts work manually; fix and replay the queue |
| 4 | Cost or quality drift | Flag change or rollback through the normal pipeline |

Incidents follow the bank's process in ServiceNow; this table sets the agent-specific first moves.

## 4. Cost

- Per alert: token budget and hard cap, with the model tier set per agent.
- Per month: a budget per environment with alerts at 80% and 100%.
- Reported: cost per alert and per closed alert, against analyst time saved.

Rough estimate per alert, to confirm against Bedrock pricing in the build: Triage about 10,000 tokens on Haiku, each investigator about 30,000 on Sonnet, Drafter about 15,000 on Sonnet, Checker about 15,000 on Opus. That's around 130,000 tokens, roughly A$1 to A$2 an alert in model costs, plus small AgentCore and Step Functions charges. Against about 30 minutes of analyst time saved, it pays for itself many times over. At about 500 alerts a day that's about A$15,000 to A$30,000 a month, up to about three times the A$10,000 prod budget, so prod starts as a pilot: about 300 alerts a day, retail banking only (the business\_lines flag), with Haiku writing the closure rationale for alerts Triage reads as likely false positives (haiku\_closures). The pilot itself is about A$9,000 to A$18,000 a month, so it only fits the budget if an alert costs about A$1.11 or less, and the shadow stage has to confirm that. Scale up when the assisted gate holds for three months and cost per alert stays under A$1.50 (decisions 0095, 0103 and 0104).

## 5. Recovery

| Item | Target |
| --- | --- |
| Tier | Important, not critical: manual work is the fallback |
| Primary | Sydney |
| Standby | Melbourne: images, prompts, flags, Terraform state and the audit record replicated. AgentCore isn't fully offered in Melbourne yet, so until it is, recovery relies on Sydney's multi-zone services plus manual work; switch to a warm standby once it is |
| Recovery time | Within four hours |
| Data loss | No decisions lost; in-flight runs restart from the alert |
| Tested | Failover drill twice a year; kill switch drill quarterly; a tipping-off tabletop yearly. Each drill is written up in `docs/drills/` with its time to stop (decision 0090) |

*Whatever fails, every alert still reaches an analyst (Fallback · every failure ends with an analyst)*

```mermaid
flowchart TD
  F1[Tool error] --> AN((Analyst, with a banner))
  F2[Step or token cap] --> AN
  F3[Schema fails twice] --> AN
  F4[Checker fails twice] --> AN
  F5[Model or AgentCore down] --> AN
  F6[Kill switch on] --> AN
```

The agents speed the work up but are never the only path: any failure hands the alert to a person.

## 6. Runbooks

Kept in the repo under docs/runbooks/, one page each:

- Kill switch: turn agents off with the app flag, or ask the platform team for the landing zone's AI kill switch, which blocks every model and agent call for the account; confirm alerts route to analysts.
- Turn off one agent.
- Roll back an agent, prompt or model version.
- Replay alerts after an outage.
- Suspected prompt injection.
- Suspected tipping off or data leak.
- Fail over to Melbourne, and back.
- Rotate or revoke agent credentials.
- Rebuild the knowledge base from the repo.

Every runbook uses the same template as the landing zone's: a table of Use when, Who and Tell (who to tell), then Steps (numbered, with the exact commands or console paths), Verify and Rollback.
