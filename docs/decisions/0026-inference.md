# 0026. Inference

**Status:** Accepted, 19 December 2026

## Context

Restricted data and model calls must stay in Australia.

## Decision

The Australian cross-region inference profile (Sydney and Melbourne).

## Rationale

Capacity headroom while data stays in Australia.

## Implications

Model IDs in agent.yaml use the au. profile, through the app's application inference profile.
