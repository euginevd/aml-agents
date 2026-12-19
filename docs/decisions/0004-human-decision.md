# 0004. Human decision

- Area: Agents
- Date: 2026-12-19

## Context

The AML/CTF Act puts the reporting obligation on the bank, and the bank answers for each report through its people.

## Decision

The analyst approves, closes and lodges. No agent can.

## Why

AUSTRAC accountability stays with a person.

## Consequences

No agent has a tool that closes, approves or lodges. The workflow waits on a task token held by the case system until the analyst acts.

## Status

Accepted
