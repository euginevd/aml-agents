# 0036. Flag changes

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

## Context

A typo in a flag could switch off the Checker or set the token cap to zero.

## Decision

Flag changes go through Git and the pipeline, with AppConfig validators and gradual rollout, logged in CloudTrail.

## Rationale

Flags are production changes and get the same control.

## Implications

A JSON Schema validator rejects out-of-range values, in tests and in AppConfig.
