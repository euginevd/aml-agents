# 0076. AgentCore Identity: workload identities, no token vault

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 19 December 2026.

Partly superseded by [0080](0080-app-roles.md) (workload identities are built here).

## Context

Security 6 gives each agent its own AgentCore workload identity and has outbound tokens come from the AgentCore token vault. In the build, every outbound call is either Bedrock or the Gateway, and both take the agent's IAM role. No tool calls a system that wants an OAuth token or an API key.

## Decision

Each agent keeps its vended workload identity (`amla-<env>-<agent>`) and vended IAM role, and the runtime gets the identity's name. Tools are reached only through the Gateway, signed with the agent's role, and the per-alert scope and the analyst's identity ride in the run grant (decision 0049). No credential providers and no token vault are built.

## Rationale

Nothing outbound needs a stored credential, so a token vault would hold nothing. The run grant does what the spec wants the short-lived token to do: it is scoped to one alert, expires with the step, carries the analyst, and is added outside the model.

## Implications

If a real bank system behind the Gateway needs OAuth, the Gateway target gets an AgentCore credential provider for it, built by the landing zone with the gateway, and this record is superseded. Inbound, runs still start from the case system's event with the analyst's identity; there's no user login to the agents.
