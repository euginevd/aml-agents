# 0119. Records and recovery

**Status:** Accepted, 25 December 2026

Replaces [0021](archive/0021-resilience.md), [0027](archive/0027-retention.md), [0042](archive/0042-melbourne-copies.md) and [0061](archive/0061-audit-buckets.md).

## Context

The AML/CTF Act needs records kept for seven years. The landing zone vends Sydney only, and AgentCore isn't fully offered in Melbourne yet.

## Risks

Audit records are changed or lost, or analysts can't work alerts when Sydney or the agents are down.

## Decision

Sydney runs the app, and Melbourne holds copies.

- **Audit record:** what went in and out, citations, decisions and versions, kept seven years in a bucket nobody can overwrite.
- **Raw traces:** 90 days. Both have personal data masked.
- **Two buckets:** one for the audit record, and one for what each release publishes.
- **Copies:** this repo copies images, prompts, flags and the audit record to Melbourne. Copying the Terraform state is an ask of the landing zone.
- **If agents are down:** analysts work alerts by hand.
- **Later:** Melbourne becomes a warm standby once AgentCore is fully offered there.

## Rationale

- Records are kept without holding raw logs longer than needed.
- Agents speed the work up, but the bank can run without them, as CPS 230 expects.

## Implications

- The targets are four hours to recover and at most one hour of data lost.
- Prod's audit bucket can't be shortened or emptied by anyone for seven years.
- The Melbourne copies use a key this repo owns.

## Review

Look at this again when AgentCore is fully offered in Melbourne.

Failing over is in the [runbook](../runbooks/fail-over-to-melbourne.md).
