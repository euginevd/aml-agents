# 0005. Agent isolation

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

Prompt injection through payment text is the main threat. If one agent is fooled, it shouldn't be able to steer the others or reach their tools.

## Decision

Each agent has its own identity, tools and prompt. Only the workflow passes work between them.

## Rationale

Limits what one fooled agent can reach.

## Implications

Six IAM roles and workload identities, six tool lists, six Guardrails profiles. Agents never call each other.
