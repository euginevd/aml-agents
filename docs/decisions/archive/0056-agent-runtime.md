# 0056. Agents on AgentCore Runtime

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec doesn't say how the workflow talks to a running agent.

## Decision

Each agent is its own AgentCore Runtime with one entrypoint (`aml_runtime.serve`). The workflow's steps invoke it with a fixed payload (agent, input, grant ID, tokens used so far) and get back the output and usage, or an error. Investigators reach their tools over MCP at the AgentCore Gateway, signed with their own role, with the run grant added outside the model.

## Rationale

Agents 4 and 6: an agent per container, its own identity, tools only through the Gateway.

## Implications

Locally the same dispatch runs in process with the model double and the in-process gateway, so the payloads tested here are the ones the Runtime gets.
