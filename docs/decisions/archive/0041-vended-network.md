# 0041. Vended network

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec expected network vending to follow later and left the standalone flag to cover it.

## Decision

Build no network, endpoints or NAT. AgentCore Runtime and the Lambda functions attach to the subnets in SUBNET_IDS_JSON, in the VPC named by VPC_ID.

## Rationale

The landing zone now vends a private /22 VPC with subnets in two zones (important tier), S3 and DynamoDB gateway endpoints, and interface endpoints through the hub's Route 53 Profile. AGENTS.md says not to create networks.

## Implications

infra/ takes `vpc_id` and `subnet_ids` as variables set from the GitHub environment. Only security groups for the app's own functions are created, inside the vended VPC. The sandbox has no VPC and runs its Lambdas outside one.
