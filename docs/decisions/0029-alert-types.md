# 0029. Alert types

## Context

Sanctions name matches are a separate screening queue in real banks.

## Decision

Structuring, money mule, rapid pass-through and high-risk overseas transfer, mostly false positives. Structuring rolls out first.

Mirrors a real transaction monitoring queue.

## Consequences

The generator plants all four, mostly as false positives. Screening still checks sanctions and PEPs on every alert.
