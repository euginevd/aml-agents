---
type: runbook
owner: on-call engineers
status: current
last-reviewed: 2026-12-19
---

# Replay alerts after an outage

## When to use

Alerts were assigned while the agents, Step Functions or EventBridge were down, or the "alert waiting" or
"workflow failures" alarm fired.

## Who runs it

The on-call engineer. No approval needed: a replay only produces drafts for analysts.

## Steps

1. List the affected runs: in the Step Functions console filter `aml-agents-<env>-workflow` by Failed or Timed out
   since the outage began, or search the intake bus's archive for alert.assigned events in that window.
2. Skip any alert the analyst has already decided or is working by hand (its status in the case system is
   approved, closed, escalated or manual).
3. For each of the rest, start a new execution with the original event as input
   (`aws stepfunctions start-execution --state-machine-arn <arn> --input file://event.json`). Runs start from the
   alert, so nothing is lost (spec Operations 5).
4. Watch the SMR deadline alarm: replayed alerts near their deadline go to analysts first.

## How to confirm it worked

New executions reach WaitForAnalyst and the case system shows a package for each replayed alert.

## How to undo it

Not applicable: the analyst decides on every package.

## Who to tell

The analysts' team leader, with the list of replayed alerts.
