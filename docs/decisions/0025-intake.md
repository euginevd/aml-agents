# 0025. Intake

- Area: Delivery
- Date: 2026-12-19

## Context

Polling the case system would add load and delay and blur the audit trail.

## Decision

The case system raises an event on assignment; EventBridge starts one Step Functions run per alert.

## Why

Event-driven, no polling, and each alert is its own audited run.

## Consequences

schemas/intake-event.v1.json defines the `alert.assigned` event.

## Status

Accepted
