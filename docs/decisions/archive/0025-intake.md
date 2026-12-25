# 0025. Intake

**Status:** Superseded by [0107](../0107-workflow.md), 25 December 2026. Accepted 19 December 2026.

## Context

Polling the case system would add load and delay and blur the audit trail.

## Decision

The case system raises an event on assignment; EventBridge starts one Step Functions run per alert.

## Rationale

Event-driven, no polling, and each alert is its own audited run.

## Implications

schemas/intake-event.v1.json defines the `alert.assigned` event.
