# 0027. Retention

**Status:** Superseded by [0119](../0119-records-and-recovery.md), 25 December 2026. Accepted 19 December 2026.

## Context

The AML/CTF Act requires seven-year records, but raw traces hold more personal data than the record needs.

## Decision

The audit record (inputs, outputs, citations, decisions, versions) is kept seven years; raw traces 90 days; both with personal data masked.

## Rationale

Meets AML record-keeping without hoarding raw logs.

## Implications

An immutable audit bucket with seven-year object lock; trace logs expire after 90 days.
