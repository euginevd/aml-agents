# 0043. Deploy matrix

**Status:** Superseded by [0115](../0115-pipeline.md), 25 December 2026. Accepted 19 December 2026.

## Context

The landing zone's first request only had dev and prod.

## Decision

The pipeline deploys dev, then test, then prod, read from ENVIRONMENTS_JSON. The prod job is wired but disabled.

## Rationale

aml-agents-test now exists in the landing zone code, so test is a real stage where the full golden set and red team gate releases.

## Implications

The deploy workflow skips prod with a condition that's off. Nothing deploys until the vended variables exist.
