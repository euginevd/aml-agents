# 0021. Resilience

**Status:** Superseded by [0119](../0119-records-and-recovery.md), 25 December 2026. Accepted 19 December 2026.

## Context

AgentCore isn't fully offered in Melbourne yet.

## Decision

Sydney primary across availability zones. Analysts work alerts manually if agents are down. Melbourne holds copies of images, prompts, state and the audit record, and becomes a warm standby once AgentCore is fully offered there.

## Rationale

Agents speed the work but aren't a single point of failure (CPS 230).

## Implications

Every failure path ends with an analyst. Recovery target is four hours.
