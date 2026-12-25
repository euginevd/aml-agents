# 0035. Runtime flags

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

## Context

The kill switch and limits must change in minutes, not a release.

## Decision

AWS AppConfig feature flags, read by the workflow and agents at run time.

## Rationale

Switch features on and off without a redeploy.

## Implications

flags/ holds one AppConfig feature-flag file per environment, with types, defaults and ranges.
