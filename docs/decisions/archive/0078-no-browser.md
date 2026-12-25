# 0078. No AgentCore Browser

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

AgentCore Browser gives an agent a managed web browser. The Screening agent's adverse media check is the obvious use.

## Decision

Not used. Adverse media comes from the screening provider's API (`media_search`), a vetted source behind the Gateway.

## Rationale

Open web access breaks the rule that every tool is scoped to the alert (decision 0048), can't be checked by Cedar the way a tool call can, and puts the agent in front of pages anyone can write, which is the easiest route for prompt injection. Searching a customer's name on the open web from a bank's account could also leave a trace that tips them off. A screening API gives sources the bank has agreed to rely on, and a pinned list version for the audit record.

## Implications

Adverse media coverage is whatever the screening provider gives. If that's not enough, the answer is a second vetted provider behind the Gateway, not a browser.
