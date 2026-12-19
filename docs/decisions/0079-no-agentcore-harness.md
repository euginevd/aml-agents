# 0079. No AgentCore Harness

- Area: Agents
- Date: 2026-12-19

## Context

AgentCore Harness runs an agent from a declarative configuration (model, tools, skills and instructions) without code of your own. Decision 0053 built our own harness, `aml_runtime`, on Strands.

## Decision

Not used. The six agents keep running in `aml_runtime` on AgentCore Runtime.

## Why

The harness does work a configuration can't express: token and tool-call caps counted under a lock, the run grant added outside the model and stripped from what it sees, schema-checked output with one retry, finding IDs and versions set by code, and the prompt's hash pinned in agent.yaml. It also runs the same agents locally on the model double, which is how the deploy gate and the tests prove the plumbing without a cloud.

## Consequences

We maintain the harness. Revisit if AgentCore Harness can enforce these controls itself, and run locally.

## Status

Accepted
