# 0005. Agent isolation

- Area: Agents
- Date: 2026-12-19

## Context

Prompt injection through payment text is the main threat. If one agent is fooled, it shouldn't be able to steer the others or reach their tools.

## Decision

Each agent has its own identity, tools and prompt. Only the workflow passes work between them.

## Why

Limits what one fooled agent can reach.

## Consequences

Six IAM roles and workload identities, six tool lists, six Guardrails profiles. Agents never call each other.

## Status

Accepted
