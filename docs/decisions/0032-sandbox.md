# 0032. Sandbox

- Area: Flags
- Date: 2026-12-19

## Context

Without a landing zone there's no Entra ID to sign in with.

## Decision

Adds Cognito sign-in so the stubs can run in one standalone account in Sydney, with teardown in one command. Built in code, off by default; deploying it is parked for later.

## Why

Anyone can deploy and click through the whole flow at low cost.

## Consequences

The Cognito resources exist in infra/ but no environment turns them on.

## Status

Accepted
