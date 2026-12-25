# 0032. Sandbox

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

## Context

Without a landing zone there's no Entra ID to sign in with.

## Decision

Adds Cognito sign-in so the stubs can run in one standalone account in Sydney, with teardown in one command. Built in code, off by default; deploying it is parked for later.

## Rationale

Anyone can deploy and click through the whole flow at low cost.

## Implications

The Cognito resources exist in infra/ but no environment turns them on.
