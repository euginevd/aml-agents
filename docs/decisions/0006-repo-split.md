# 0006. Repo split

- Area: Agents
- Date: 2026-12-19

## Context

The landing-zones repo already vends ai-agent workloads. Recreating its pieces here would split ownership and drift.

## Decision

The landing zone vends the accounts, pipeline roles, agent identities, tool gateway, inference profile, memory and keys (and the VPC, once its blueprint does). Everything app-specific lives in this repo, which starts from the vended team-repo template.

## Why

Teams own their app; the platform stays shared.

## Consequences

This repo finds vended pieces with Terraform data sources by name. The `standalone` flag builds stand-ins only when no landing zone is present.

## Status

Accepted
