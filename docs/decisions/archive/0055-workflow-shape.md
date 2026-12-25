# 0055. Workflow shape

**Status:** Superseded by [0107](../0107-workflow.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec gives the path and the failure rules but not the states, where documents live, or how the token reaches the case system.

## Decision

The Step Functions definition (app/workflow/statemachine.asl.json) calls one Lambda per step, all from one package: intake, triage, investigate (three parallel branches a round), leads, draft, check, package, manual, hold_token, decision and timed_out. Plans, findings, drafts, verdicts and the audit record live in a run bucket, and the state carries only IDs, scope and counters. Every agent step falls back to the manual path, which still saves a package with a banner and waits for the analyst. The task token reaches the case system through a workflow-only tool, `hold_task_token`, and the wait times out a day after the SMR deadline.

## Rationale

Closest to Agents 1, 9 and 10: one fixed path, every failure ends with the analyst, and the deadline clock isn't paused for the agents.

## Implications

Each step reads the flags fresh, so the kill switch stops a run already going. The time budget (`minutes_per_alert`) is checked at every agent step. An unavailable model is retried three times with backoff (15, 30 and 60 seconds) before the manual path. A local runner (`aml_workflow.local`) executes the same definition against the stubs so every path is tested; it covers only the parts of the language the definition uses.
