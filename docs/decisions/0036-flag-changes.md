# 0036. Flag changes

- Area: Flags
- Date: 2026-12-19

## Context

A typo in a flag could switch off the Checker or set the token cap to zero.

## Decision

Flag changes go through Git and the pipeline, with AppConfig validators and gradual rollout, logged in CloudTrail.

## Why

Flags are production changes and get the same control.

## Consequences

A JSON Schema validator rejects out-of-range values, in tests and in AppConfig.

## Status

Accepted
