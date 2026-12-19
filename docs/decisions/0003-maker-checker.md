# 0003. Maker-checker

- Area: Agents
- Date: 2026-12-19

## Context

A draft SMR that reaches an analyst with a wrong amount or a tipping-off phrase wastes their time and erodes trust.

## Decision

A separate QA agent, Checker, checks every draft before an analyst sees it.

## Why

Banks require a second check, and model risk will look for it.

## Consequences

Every draft goes through Checker. A fail goes back to Drafter at most twice, then on to the analyst marked as failed.

## Status

Accepted
