# 0013. Model tiering

**Status:** Superseded by [0108](../0108-models.md), 25 December 2026. Accepted 19 December 2026.

## Context

Triage is a narrow classification. Investigation and drafting need reasoning. The Checker mustn't mark its own work.

## Decision

Haiku for Triage, Sonnet for the investigators and Drafter, Opus for Checker.

## Rationale

Cost where it's safe, and a different model checks the draft.

## Implications

Each agent.yaml pins an exact model version on the au. profile. If Opus isn't offered on the Australian profile, Checker falls back to Sonnet with its own prompt and settings.
