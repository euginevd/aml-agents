# 0080. Agent roles and workload identities built here, inside the vended boundary

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 19 December 2026.

Partly supersedes [0040](0040-vended-inputs.md), [0071](0071-app-code-and-tags.md) and [0076](0076-identity.md) (roles and workload identities).

## Context

The landing zone vended one IAM role and one AgentCore workload identity per agent, and this repo looked them up by name. Both follow the app: a new agent or a rename needed a landing zone release first. The app's other roles (tools, workflow steps, the state machine, intake, replication, log delivery, the deadline watch, the stubs) were already made here, but the vended deploy role has PowerUserAccess, which leaves out IAM, so none of them could have been created. Landing-zones decisions aws/0021 and aws/0022 fix both: the landing zone vends a permissions boundary instead of the roles, and its deploy role, SCP and Checkov checks hold every team role inside it.

## Decision

Make every IAM role here through the landing zone's `modules/aws/app-role`, pinned to a commit. It names the role `amla-<env>-<name>` and attaches the vended boundary, `amla-<env>-boundary`, whose ARN arrives as `PERMISSIONS_BOUNDARY_ARN`. The six agent roles (`amla-<env>-agent-<name>`, with their model, memory and tool policy) are in `agents.tf`; the rest are in `roles.tf`. Create each agent's workload identity here too, `amla-<env>-<name>`, and pass its name to the runtime.

`just check` runs `infra/scripts/check_roles.py`, which refuses a raw `aws_iam_role`, a module call without `prefix = local.name` and the vended boundary, admin managed policies, `*` on `*`, and more than one module pin. `just new-role <name> <service>` writes a new role that passes. In the sandbox, `standalone` stands in a same-named boundary.

## Rationale

Agents and the roles they run as ship in one pull request, and the app's own roles can be created at all. The landing zone still sets the most any role can do, and enforces it at apply even if a check here is skipped. The check runs today, while the landing zone's Checkov workflow here is still off (decision 0069).

## Implications

Supersedes the vended agent roles and workload identities in decisions 0040, 0071 and 0076, and the landing zone table in docs/intent.md. The names don't change. A role that needs something the boundary leaves out needs a landing-zones change. The pipeline now needs `PERMISSIONS_BOUNDARY_ARN`; `infra/scripts/env.sh` stops without it.
