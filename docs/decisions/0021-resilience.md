# 0021. Resilience

- Area: Delivery
- Date: 2026-12-19

## Context

AgentCore isn't fully offered in Melbourne yet.

## Decision

Sydney primary across availability zones. Analysts work alerts manually if agents are down. Melbourne holds copies of images, prompts, state and the audit record, and becomes a warm standby once AgentCore is fully offered there.

## Why

Agents speed the work but aren't a single point of failure (CPS 230).

## Consequences

Every failure path ends with an analyst. Recovery target is four hours.

## Status

Accepted
