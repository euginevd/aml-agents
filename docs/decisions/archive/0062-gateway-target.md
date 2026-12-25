# 0062. Tools on the vended Gateway

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec has AgentCore Policy check Cedar at the Gateway, but a policy engine attaches through the gateway's own configuration, and the gateway is vended.

## Decision

Every agent tool sits behind one Lambda target named `tools` on the vended gateway, inside the VPC. Its tool schema is generated from the tool registry into infra/gateway-tools.json (agent tools only, each with a required `_run` grant property) and published to the artefacts bucket; `just check` fails if it's stale. The vended gateway role is the only principal allowed to invoke the function. Cedar is enforced in the Lambda on every call with the same policy files the tests use, and the run grant is checked there too. The agent harness offers each agent only the tools in its agent.yaml, and strips `_run` from what the model sees.

## Rationale

Closest to Platform 1 and 11 (tools only through the Gateway, Lambda targets in the VPC, Cedar outside the model).

## Implications

Asking the landing zone to attach a policy engine to the vended gateway (or vend one) would add a second Cedar check at the Gateway itself; the Lambda check stays either way. Until then tools/list shows all nine tools to every investigator, and the harness and Cedar narrow it.
