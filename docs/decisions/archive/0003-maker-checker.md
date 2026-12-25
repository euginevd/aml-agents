# 0003. Maker-checker

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

A draft SMR that reaches an analyst with a wrong amount or a tipping-off phrase wastes their time and erodes trust.

## Decision

A separate QA agent, Checker, checks every draft before an analyst sees it.

## Rationale

Banks require a second check, and model risk will look for it.

## Implications

Every draft goes through Checker. A fail goes back to Drafter at most twice, then on to the analyst marked as failed.
