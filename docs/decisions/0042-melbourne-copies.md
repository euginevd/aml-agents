# 0042. Melbourne copies

- Area: Platform
- Date: 2026-12-19

## Context

The spec's resilience decision (0021) said Melbourne holds these copies but not who builds them.

## Decision

This repo builds its own Melbourne copies of container images, prompts, flags, Terraform state and the audit record, using S3 replication and ECR replication, with resources named for Melbourne (`-mel`).

## Why

The landing zone vends Sydney only, as a tier-important warm standby (RTO 4 hours, RPO 1 hour). Replication keeps the copies inside the RPO without any manual step.

## Consequences

infra/ adds replication rules and Melbourne buckets and registry rules. The state bucket is vended, so its replication is a documented ask in the runbook rather than code here. Amends 0021.

## Status

Accepted
