# 0019. Go-live bar

- Area: Delivery
- Date: 2026-12-19

## Context

Without a written bar, go-live becomes a matter of opinion.

## Decision

The golden set meets every Assurance 2 bar before shadow; 80% live match with analysts in shadow before assisted.

## Why

A clear, testable gate.

## Consequences

evals/run.sh exits non-zero on any missed bar, which stops the deploy.

## Status

Accepted
