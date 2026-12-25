# 0111. Landing zone

**Status:** Accepted, 25 December 2026

Replaces [0006](archive/0006-repo-split.md), [0040](archive/0040-vended-inputs.md), [0041](archive/0041-vended-network.md), [0060](archive/0060-vended-ids.md), [0071](archive/0071-app-code-and-tags.md), [0076](archive/0076-identity.md) and [0080](archive/0080-app-roles.md).

## Context

The landing zone already vends accounts, networks and shared AI services. Building them again here would split ownership.

## Risks

The app and the platform drift apart, or a role here gets more access than the bank allows.

## Decision

The landing zone vends the accounts, network, pipeline roles, tool gateway and its policy engine, key and permissions boundary. Everything specific to the app lives in this repo.

- **Finding vended pieces:** from the GitHub environment's variables, or by name. Every name starts with `amla-<env>`.
- **Network:** the app builds none. It attaches to the vended subnets.
- **Roles:** this repo makes every app role and agent identity, through the landing zone's `app-role` module and inside its boundary.
- **Tags:** the landing zone's six mandatory ones.
- **Credentials:** no token vault, because every outbound call uses the agent's own role.

## Rationale

- Teams own their app, and the platform stays shared.
- Agents and their roles ship in one pull request, and the landing zone still sets the most any role can do.
- A token vault would hold nothing.

## Alternatives

- **Agent roles vended by the landing zone:** a new agent or a rename needed a platform release first.

## Implications

- A role that needs something outside the boundary needs a landing-zones change.
- The gateway's ID is looked up with the AWS CLI, because the Terraform provider can't find it by name.
- The GitHub repo and the metrics keep the name `aml-agents`.

## Review

Look at this again if a bank system behind the Gateway needs its own credentials.

What the app depends on is in [Dependencies](../spec/dependencies.md).
