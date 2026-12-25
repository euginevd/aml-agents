# 0073. Cedar at the Gateway through AgentCore Policy

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

Platform 1 has AgentCore Policy check Cedar outside the model. Decision 0062 put the check in the tools Lambda because a policy engine attaches through the gateway's own configuration, and the landing zone owns the gateway. A check in our own code reads less well to a regulator than one the platform enforces. AgentCore Policy also can't see what the Lambda sees: its entities are the caller's IAM role, `<target>___<tool>` actions, the gateway ARN and the tool's input, not the alert, scope or analyst.

## Decision

Two layers. The first is AgentCore Policy at the Gateway: one `permit` per agent with tools, naming its vended role (`arn:aws:sts::<account>:assumed-role/amla-<env>-agent-<agent>`), its own tools on the `tools` target, the vended gateway's ARN, and requiring a `_run` grant in the input. Everything else is denied by default, so Triage, the Drafter and the Checker can't call anything. The policies are generated from the tool registry into infra/gateway-policies.json (`just generate`, checked by `just check`) and written into the engine by infra/gateway_policy.tf. The second layer is unchanged: the tools Lambda checks policies/cedar/ on every call, with scope, analyst and grant.

The landing zone owns the engine, as it owns the gateway. It vends one named `amla_<env>_syd_tools_policy` and attaches it, and the pipeline looks it up by name. Until it exists, `policy_engine_id` is empty and no gateway policies are written. In the sandbox the stand-in gateway gets its own engine, in `ENFORCE`.

## Rationale

Policy enforced by the platform, outside this repo's code, is the stronger control and what the spec asks for. Keeping the Lambda check means a misconfigured engine, or one left in `LOG_ONLY`, can't widen access, and scope still needs the grant only the Lambda can read. Generating both layers from one registry stops them drifting; a test checks they permit exactly the same tools.

## Implications

The landing zone is asked to vend and attach the engine, `LOG_ONLY` first and `ENFORCE` after dev shows no unexpected denials, and to grant the gateway and deploy roles the policy permissions ([production guide](../../guides/production.md)). Tool denials at the Gateway land in the gateway's logs, not the tools Lambda's, so the tool-denial alarm (decision 0065) needs a metric filter on them once the landing zone says where they go. Policies name exact ARNs, as AgentCore requires, so a renamed role or gateway fails the policy at deploy rather than opening access. This supersedes the last paragraph of 0062.
