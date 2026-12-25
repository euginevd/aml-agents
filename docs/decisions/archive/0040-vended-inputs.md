# 0040. Vended inputs

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 19 December 2026.

Partly supersedes [0033](0033-standalone.md). Partly superseded by [0071](0071-app-code-and-tags.md) (names) and [0080](0080-app-roles.md) (roles and workload identities).

## Context

The spec's standalone flag stood in for the network and AI gateway while the landing zone was in progress. Eugine confirmed the vended inputs are now real, though the accounts are still code only.

## Decision

Read the landing zone's GitHub environment variables (AWS_DEPLOY_ROLE_ARN, AWS_PLAN_ROLE_ARN, AWS_REGION, STATE_BUCKET, FIRST_ENVIRONMENT, ENVIRONMENTS_JSON, TAGS_JSON, VPC_ID and SUBNET_IDS_JSON) and look up the rest with Terraform data sources by name: agent roles `aml-agents-<env>-agent-<name>`, workload identities `aml-agents-<env>-<name>`, the gateway `aml-agents-<env>-syd-tools`, the inference profile `aml-agents-<env>-syd`, the memory `aml_agents_<env>_syd_memory` and the KMS key `alias/aml-agents-<env>`. The `standalone` flag is kept only for the sandbox case.

## Rationale

The landing zone's side is final (landing-zones #106 and #107), and these are the names its ai-agent blueprint and the aml-agents tenant folders create.

## Implications

infra/ has no fallback to stand-ins in dev, test or prod. With `standalone` on (sandbox only) it builds same-named stand-ins. Supersedes the scope of 0033.
