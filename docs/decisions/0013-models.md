# 0013. Model tiering

## Context

Triage is a narrow classification. Investigation and drafting need reasoning. The Checker mustn't mark its own work.

## Decision

Haiku for Triage, Sonnet for the investigators and Drafter, Opus for Checker.

Cost where it's safe, and a different model checks the draft.

## Consequences

Each agent.yaml pins an exact model version on the au. profile. If Opus isn't offered on the Australian profile, Checker falls back to Sonnet with its own prompt and settings.
