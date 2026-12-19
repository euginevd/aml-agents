# 0012. Step Functions workflow

- Area: Build
- Date: 2026-12-19

## Context

The workflow needs a parallel step, a bounded loop, retries and a wait for a person that can last days.

## Decision

AWS Step Functions runs the workflow.

## Why

Fixed order with a visual audit trail.

## Consequences

The definition lives in app/workflow/. The analyst wait uses a task token. Each alert is its own execution.

## Status

Accepted
