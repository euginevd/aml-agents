---
type: runbook
owner: platform team
status: current
last-reviewed: 2026-12-19
---

# Fail over to Melbourne, and back

## When to use

Sydney is impaired for longer than the alerts can wait. Recovery target is four hours (spec Operations 5).

## Who runs it

The incident lead decides; the platform team runs it.

## Steps

1. Analysts work alerts by hand straight away: the agents are never the only path.
2. Until AgentCore is fully offered in Melbourne, there's nothing to fail over to: the plan is Sydney's multi-zone
   services plus manual work. Confirm the Melbourne copies are current: the audit and artefacts buckets
   (`aml-agents-<env>-audit-mel-*`, `-artefacts-mel-*`) and the ECR images replicate within 15 minutes.
3. Once AgentCore is offered in Melbourne (warm standby), deploy the same commit with the Melbourne provider as
   primary, pointing at the Melbourne buckets and images, then [replay](replay-alerts.md) the alerts that missed
   the agents.

## How to confirm it worked

Replication metrics show no pending objects; after a warm-standby failover, new runs reach analysts from
Melbourne.

## How to undo it

Deploy back to Sydney once it's healthy and replay anything assigned during the switch. Run documents written in
Melbourne are copied back before Melbourne is scaled down.

## Who to tell

The product owner, the analysts' team leader, and the compliance officer if SMR deadlines are at risk. Drilled
twice a year.
