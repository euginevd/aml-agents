# 0049. Run grants for the Gateway Lambda

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec says what identity and scope ride with a call, not how they reach a Lambda target behind AgentCore Gateway.

## Decision

Before each round the workflow writes a short-lived run grant per agent (caller, alert, analyst, trace, in-scope customers and accounts, expiry) to a grant table. The agent harness adds the grant ID to each tool call outside the model. The Gateway Lambda target looks the grant up and builds the scope from it; anything the model passes about who or what is ignored.

## Rationale

Agents 6 asks for credentials scoped to one alert that expire when the step ends, and the analyst's identity on every call. A grant keeps that out of the model's reach.

## Implications

infra/ adds a DynamoDB grant table with a TTL (phase 8). A call with no live grant is refused and raises the tool-denial alarm. Locally, tests call the same handler with an in-memory grant store.
