---
type: runbook
owner: on-call engineers
status: current
last-reviewed: 2026-12-20
---

# Replay alerts after an outage

## When to use

Alerts were assigned while the agents, Step Functions or EventBridge were down, or the "alert waiting" or
"workflow failures" alarm fired.

## Who runs it

The on-call engineer. No approval needed: a replay only produces drafts for analysts.

## Steps

1. List the affected runs: in the Step Functions console filter `amla-<env>-workflow` by Failed or Timed out
   since the outage began, or search the intake bus's archive for alert.assigned events in that window.
2. Skip any alert the analyst has already decided or is working by hand (its status in the case system is
   approved, closed, escalated or manual).
3. For each failed run, redrive it: `aws stepfunctions redrive-execution --execution-arn <arn>`. It carries on from
   the step that failed, as the same execution, so it still holds its claim on the alert. A run past its time budget
   goes to the analyst by hand. Don't start a new execution for a failed run: it ends in `Duplicate`.
4. For each alert that never started a run, start one with the original event as input
   (`aws stepfunctions start-execution --state-machine-arn <arn> --input file://event.json`).
5. If a failed run can't be redriven (it's over 14 days old, or the state machine itself was wrong), give the alert to
   its analyst to work by hand.
6. Watch the SMR deadline alarm: replayed alerts near their deadline go to analysts first.

## How to confirm it worked

Redriven and new executions reach WaitForAnalyst, none of them ends in `Duplicate`, and the case system shows a
package for each replayed alert.

## How to undo it

Not applicable: the analyst decides on every package.

## Who to tell

The analysts' team leader, with the list of replayed alerts.
