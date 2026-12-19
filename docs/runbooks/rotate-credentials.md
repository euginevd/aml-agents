---
type: runbook
owner: security, with the platform team
status: current
last-reviewed: 2026-12-19
---

# Rotate or revoke agent credentials

## When to use

An agent's role or workload identity may be misused, or a run grant leaked.

## Who runs it

Security decides; the platform team changes vended identities; on-call handles grants.

## Steps

1. There are no stored keys: agents use their vended IAM roles and short-lived tokens. To cut off an agent now,
   [turn it off](turn-off-one-agent.md).
2. Revoke its active sessions: ask the platform team to add a deny-before-now condition
   (`aws:TokenIssueTime`) to the agent's vended role, as in the landing zone's break-glass runbook.
3. Run grants expire with their step (decision 0049). To kill one early, delete its item from
   `aml-agents-<env>-run-grants`.
4. If the workload identity itself is suspect, the platform team recreates it through a landing zone Modify
   request; this repo picks up the same name.

## How to confirm it worked

CloudTrail shows the role's old sessions denied; the gateway logs `no_grant` for the deleted grant.

## How to undo it

Remove the deny condition once the cause is fixed.

## Who to tell

Security and the platform team.
