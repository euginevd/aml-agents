# 0060. Looking up the gateway and memory

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 19 December 2026.

Partly superseded by [0071](0071-app-code-and-tags.md) (names).

## Context

The spec says data sources, but two of the six vended pieces have none.

## Decision

Agent roles, the KMS key and the inference profile are found by name with Terraform data sources (the profile by name in the account's list of application profiles, since its ID is generated). The AWS provider (6.75.0) has no data source for AgentCore gateways or memories, and the landing zone doesn't tag them, so the pipeline looks their IDs up by name with the AWS CLI before plan (`list-gateways`, `list-memories`) and passes them as TF_VAR_gateway_id and TF_VAR_memory_id. Preconditions fail the plan if either is missing or the profile isn't found.

## Rationale

Closest to Platform 11 (find vended pieces by name) given what the provider offers.

## Implications

Two follow-ups would remove the CLI step: the landing zone vending GATEWAY_ID and MEMORY_ID as environment variables, or the provider adding data sources. Workload identities are addressed by name already, so they need no lookup.
