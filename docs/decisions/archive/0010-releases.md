# 0010. Releases

**Status:** Superseded by [0114](../0114-releases.md), 25 December 2026. Accepted 19 December 2026.

## Context

Model behaviour can regress without any code change, so the normal test gate isn't enough.

## Decision

Pull request, golden-set evals, approval, shadow, then live. Rollback by redeploy.

## Rationale

The bank's change process with an eval gate added.

## Implications

evals/run.sh gates every deploy. New versions run in shadow before taking over. Every draft records the versions that made it.
