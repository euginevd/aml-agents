# 0006. Repo split

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 19 December 2026.

## Context

The landing-zones repo already vends ai-agent workloads. Recreating its pieces here would split ownership and drift.

## Decision

The landing zone vends the accounts, pipeline roles, agent identities, tool gateway, inference profile, memory and keys (and the VPC, once its blueprint does). Everything app-specific lives in this repo, which starts from the vended team-repo template.

## Rationale

Teams own their app; the platform stays shared.

## Implications

This repo finds vended pieces with Terraform data sources by name. The `standalone` flag builds stand-ins only when no landing zone is present.
