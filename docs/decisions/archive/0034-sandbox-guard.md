# 0034. Sandbox guard

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

## Context

A flag set wrong in a settings file is an easy mistake.

## Decision

Terraform preconditions fail the plan if `sandbox` is on in any landing zone account, or `stubs` is on in prod.

## Rationale

Stops a stub or Cognito pool slipping into prod.

## Implications

`terraform test` covers both guards.
