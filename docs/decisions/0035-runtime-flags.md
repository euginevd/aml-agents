# 0035. Runtime flags

## Context

The kill switch and limits must change in minutes, not a release.

## Decision

AWS AppConfig feature flags, read by the workflow and agents at run time.

Switch features on and off without a redeploy.

## Consequences

flags/ holds one AppConfig feature-flag file per environment, with types, defaults and ranges.
