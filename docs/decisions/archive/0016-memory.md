# 0016. Memory

**Status:** Superseded by [0109](../0109-prompts-and-knowledge.md), 25 December 2026. Accepted 19 December 2026.

Consequence superseded by [0081](0081-final-remediation.md): no agent uses memory, and the agent roles have no access to it.

## Context

Long-term memory would let one customer's facts surface in another's case.

## Decision

Short-term memory, one case only.

## Rationale

No customer context leaks between cases.

## Implications

AgentCore Memory keeps one session per case and expires events after 30 days.
