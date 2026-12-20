# 0012. Step Functions workflow

## Context

The workflow needs a parallel step, a bounded loop, retries and a wait for a person that can last days.

## Decision

AWS Step Functions runs the workflow.

Fixed order with a visual audit trail.

## Consequences

The definition lives in app/workflow/. The analyst wait uses a task token. Each alert is its own execution.
