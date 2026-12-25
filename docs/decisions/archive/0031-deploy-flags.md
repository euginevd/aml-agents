# 0031. Deploy flags

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

## Context

Stubs and a Cognito pool are useful in dev and test but dangerous in prod.

## Decision

Terraform variables decide what gets built; when a flag is off, its resources never exist. Three deploy flags: `stubs`, `sandbox` and `standalone`.

## Rationale

Test scaffolding can never reach a real environment.

## Implications

Each flag gates resources with `count` or `for_each`. Each environment's settings file sets them.
