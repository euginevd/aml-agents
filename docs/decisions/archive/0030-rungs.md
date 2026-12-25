# 0030. Rungs

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

Every step could be an agent, but most don't need to choose their own next lookup.

## Decision

The lowest rung per part: code for fixed answers; model plus retrieval for Triage and Drafter; code plus model for Checker; agents with tools only for Diligence, Transactions and Screening.

## Rationale

Each rung adds cost and risk, so each is earned. The money mule proof case shows why tools are needed.

## Implications

Only three agents get tools. Triage, Drafter and Checker are single model calls, and Checker's fact-matching is code.
