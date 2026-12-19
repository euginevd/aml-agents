# 0033. Standalone

- Area: Flags
- Date: 2026-12-19

## Context

The landing zone's test account, agent identities and network vending aren't built yet.

## Decision

One flag stands in for the landing zone pieces (network, AI gateway) when none is present.

## Why

The demo runs without the landing zone.

## Consequences

With `standalone` off, infra/ reads vended pieces with data sources by the names in intent 4.1 and Platform 11. With it on, it builds stand-ins with the same names.

## Status

Accepted
