# 0027. Retention

- Area: Delivery
- Date: 2026-12-19

## Context

The AML/CTF Act requires seven-year records, but raw traces hold more personal data than the record needs.

## Decision

The audit record (inputs, outputs, citations, decisions, versions) is kept seven years; raw traces 90 days; both with personal data masked.

## Why

Meets AML record-keeping without hoarding raw logs.

## Consequences

An immutable audit bucket with seven-year object lock; trace logs expire after 90 days.

## Status

Accepted
