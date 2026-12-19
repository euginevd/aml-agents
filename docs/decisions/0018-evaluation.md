# 0018. Evaluation

- Area: Delivery
- Date: 2026-12-19

## Context

The system is a high-rated model under the bank's model risk policy.

## Decision

A golden set of labelled alerts, reviewed by senior analysts, scored on grounding, completeness, typology and tipping-off; an automated judge plus human sampling; online evals on live traffic.

## Why

Model risk needs evidence before and after go-live.

## Consequences

evals/ holds the golden set, the scorers and the red-team library. The same scorers run on a sample of live drafts.

## Status

Accepted
