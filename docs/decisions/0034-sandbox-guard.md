# 0034. Sandbox guard

- Area: Flags
- Date: 2026-12-19

## Context

A flag set wrong in a settings file is an easy mistake.

## Decision

Terraform preconditions fail the plan if `sandbox` is on in any landing zone account, or `stubs` is on in prod.

## Why

Stops a stub or Cognito pool slipping into prod.

## Consequences

`terraform test` covers both guards.

## Status

Accepted
