# 0002. Six agents

- Area: Agents
- Date: 2026-12-19

## Context

Analysts already split alert work into triage, customer due diligence, transaction analysis, screening, drafting and QA.

## Decision

Six agents with one-word names: Triage, Diligence, Transactions, Screening, Drafter and Checker.

## Why

Each maps to a step an analyst does today, named as the bank names them.

## Consequences

Folders, identities, flags and dashboards use these six names. A new agent needs a new identity through a landing zone Modify request.

## Status

Accepted
