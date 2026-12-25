# 0042. Melbourne copies

**Status:** Superseded by [0119](../0119-records-and-recovery.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec's resilience decision (0021) said Melbourne holds these copies but not who builds them.

## Decision

This repo builds its own Melbourne copies of container images, prompts, flags, Terraform state and the audit record, using S3 replication and ECR replication, with resources named for Melbourne (`-mel`).

## Rationale

The landing zone vends Sydney only, as a tier-important warm standby (RTO 4 hours, RPO 1 hour). Replication keeps the copies inside the RPO without any manual step.

## Implications

infra/ adds replication rules and Melbourne buckets and registry rules. The state bucket is vended, so its replication is a documented ask in the runbook rather than code here. Amends 0021.
