# 0016. Memory

> Consequence superseded by [0081](0081-final-remediation.md): no agent uses memory, and the agent roles have no access to it.

## Context

Long-term memory would let one customer's facts surface in another's case.

## Decision

Short-term memory, one case only.

No customer context leaks between cases.

## Consequences

AgentCore Memory keeps one session per case and expires events after 30 days.
