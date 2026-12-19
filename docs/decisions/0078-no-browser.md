# 0078. No AgentCore Browser

- Area: Tools
- Date: 2026-12-19

## Context

AgentCore Browser gives an agent a managed web browser. The Screening agent's adverse media check is the obvious use.

## Decision

Not used. Adverse media comes from the screening provider's API (`media_search`), a vetted source behind the Gateway.

## Why

Open web access breaks the rule that every tool is scoped to the alert (decision 0048), can't be checked by Cedar the way a tool call can, and puts the agent in front of pages anyone can write, which is the easiest route for prompt injection. Searching a customer's name on the open web from a bank's account could also leave a trace that tips them off. A screening API gives sources the bank has agreed to rely on, and a pinned list version for the audit record.

## Consequences

Adverse media coverage is whatever the screening provider gives. If that's not enough, the answer is a second vetted provider behind the Gateway, not a browser.

## Status

Accepted
