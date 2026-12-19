# 0031. Deploy flags

- Area: Flags
- Date: 2026-12-19

## Context

Stubs and a Cognito pool are useful in dev and test but dangerous in prod.

## Decision

Terraform variables decide what gets built; when a flag is off, its resources never exist. Three deploy flags: `stubs`, `sandbox` and `standalone`.

## Why

Test scaffolding can never reach a real environment.

## Consequences

Each flag gates resources with `count` or `for_each`. Each environment's settings file sets them.

## Status

Accepted
