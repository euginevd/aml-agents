# 0061. Audit and artefact buckets

**Status:** Superseded by [0119](../0119-records-and-recovery.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec asks for an immutable audit record and Melbourne copies but not how many buckets, or how the copies are keyed when the landing zone vends Sydney only.

## Decision

Two buckets in Sydney, both on the vended KMS key, versioned, TLS only, with public access blocked: `audit` holds every run's documents (plan, findings, drafts, verdicts, package, decision; AML_RUN_BUCKET) and the tool-call audit lines, under a seven-year object lock (governance mode in dev and test, compliance mode in prod); `artefacts` holds what each release publishes (prompts, flags, knowledge sources). Each replicates to a Melbourne bucket named `-mel` with Replication Time Control (15 minutes), encrypted with a Melbourne key this repo owns. Images replicate to Melbourne through the registry's replication rule for the `aml-agents-<env>/` prefix.

## Rationale

Closest to Assurance 6, decision 0027 (seven years, immutable) and 0042 (Melbourne copies within the RPO).

## Implications

The run documents are the audit record, so there's no separate copy step. Delete markers aren't replicated, and the lock stops deletes inside the retention period anyway. The ECR replication rule is registry-wide, which is fine because the account belongs to this app alone. Terraform state replication stays an ask to the landing zone, since the state bucket is vended.
