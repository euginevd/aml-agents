# 0018. Evaluation

**Status:** Superseded by [0113](../0113-evaluation.md), 25 December 2026. Accepted 19 December 2026.

## Context

The system is a high-rated model under the bank's model risk policy.

## Decision

A golden set of labelled alerts, reviewed by senior analysts, scored on grounding, completeness, typology and tipping-off; an automated judge plus human sampling; online evals on live traffic.

## Rationale

Model risk needs evidence before and after go-live.

## Implications

evals/ holds the golden set, the scorers and the red-team library. The same scorers run on a sample of live drafts.
