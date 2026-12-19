# 0030. Rungs

- Area: Delivery
- Date: 2026-12-19

## Context

Every step could be an agent, but most don't need to choose their own next lookup.

## Decision

The lowest rung per part: code for fixed answers; model plus retrieval for Triage and Drafter; code plus model for Checker; agents with tools only for Diligence, Transactions and Screening.

## Why

Each rung adds cost and risk, so each is earned. The money mule proof case shows why tools are needed.

## Consequences

Only three agents get tools. Triage, Drafter and Checker are single model calls, and Checker's fact-matching is code.

## Status

Accepted
