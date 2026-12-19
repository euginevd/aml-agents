# 0026. Inference

- Area: Delivery
- Date: 2026-12-19

## Context

Restricted data and model calls must stay in Australia.

## Decision

The Australian cross-region inference profile (Sydney and Melbourne).

## Why

Capacity headroom while data stays in Australia.

## Consequences

Model IDs in agent.yaml use the au. profile, through the app's application inference profile.

## Status

Accepted
