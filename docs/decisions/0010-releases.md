# 0010. Releases

- Area: Build
- Date: 2026-12-19

## Context

Model behaviour can regress without any code change, so the normal test gate isn't enough.

## Decision

Pull request, golden-set evals, approval, shadow, then live. Rollback by redeploy.

## Why

The bank's change process with an eval gate added.

## Consequences

evals/run.sh gates every deploy. New versions run in shadow before taking over. Every draft records the versions that made it.

## Status

Accepted
