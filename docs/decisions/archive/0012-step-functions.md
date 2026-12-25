# 0012. Step Functions workflow

**Status:** Superseded by [0107](../0107-workflow.md), 25 December 2026. Accepted 19 December 2026.

## Context

The workflow needs a parallel step, a bounded loop, retries and a wait for a person that can last days.

## Decision

AWS Step Functions runs the workflow.

## Rationale

Fixed order with a visual audit trail.

## Implications

The definition lives in app/workflow/. The analyst wait uses a task token. Each alert is its own execution.
