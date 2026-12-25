# 0033. Standalone

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

Partly superseded by [0040](0040-vended-inputs.md) (the stand-ins are for the sandbox only).

## Context

The landing zone's test account, agent identities and network vending aren't built yet.

## Decision

One flag stands in for the landing zone pieces (network, AI gateway) when none is present.

## Rationale

The demo runs without the landing zone.

## Implications

With `standalone` off, infra/ reads vended pieces with data sources by the names in Dependencies 1 and Platform 11. With it on, it builds stand-ins with the same names.
