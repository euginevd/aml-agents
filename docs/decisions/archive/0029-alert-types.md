# 0029. Alert types

**Status:** Superseded by [0122](../0122-rollout.md), 25 December 2026. Accepted 19 December 2026.

## Context

Sanctions name matches are a separate screening queue in real banks.

## Decision

Structuring, money mule, rapid pass-through and high-risk overseas transfer, mostly false positives. Structuring rolls out first.

## Rationale

Mirrors a real transaction monitoring queue.

## Implications

The generator plants all four, mostly as false positives. Screening still checks sanctions and PEPs on every alert.
