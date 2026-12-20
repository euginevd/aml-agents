# 0043. Deploy matrix

## Context

The landing zone's first request only had dev and prod.

## Decision

The pipeline deploys dev, then test, then prod, read from ENVIRONMENTS_JSON. The prod job is wired but disabled.

aml-agents-test now exists in the landing zone code, so test is a real stage where the full golden set and red team gate releases.

## Consequences

The deploy workflow skips prod with a condition that's off. Nothing deploys until the vended variables exist.
