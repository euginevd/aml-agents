# 0044. Flag names and alert-type flags

## Context

The spec's flag table has no flag for which alert types the agents work, and names one flag with dots.

## Decision

AppConfig flag names can't hold dots, so the spec's `agent.<name>.enabled` is `agent_<name>_enabled`. Each alert type gets its own flag (`alert_type_<type>_enabled`), on in dev and test and only structuring on in prod. Limits from Platform 13 and the online eval sample rate are number flags with ranges.

Closest to the spec: Platform 9 says a new alert type is a typology guide, eval cases and a flag, and Overview 5 rolls out structuring first.

## Consequences

flags/definitions.yaml is the source; flags/render.py builds the per-environment AppConfig files and the JSON Schema validator, and a test fails if they drift.
