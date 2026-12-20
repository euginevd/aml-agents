# 0034. Sandbox guard

## Context

A flag set wrong in a settings file is an easy mistake.

## Decision

Terraform preconditions fail the plan if `sandbox` is on in any landing zone account, or `stubs` is on in prod.

Stops a stub or Cognito pool slipping into prod.

## Consequences

`terraform test` covers both guards.
