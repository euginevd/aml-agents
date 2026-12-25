# 0002. Six agents

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

Analysts already split alert work into triage, customer due diligence, transaction analysis, screening, drafting and QA.

## Decision

Six agents with one-word names: Triage, Diligence, Transactions, Screening, Drafter and Checker.

## Rationale

Each maps to a step an analyst does today, named as the bank names them.

## Implications

Folders, identities, flags and dashboards use these six names. A new agent needs a new identity through a landing zone Modify request.
