# 0117. Flags

**Status:** Accepted, 25 December 2026

Replaces [0031](archive/0031-deploy-flags.md), [0032](archive/0032-sandbox.md), [0033](archive/0033-standalone.md), [0034](archive/0034-sandbox-guard.md), [0035](archive/0035-runtime-flags.md), [0036](archive/0036-flag-changes.md), [0044](archive/0044-flag-names.md), [0066](archive/0066-kill-switch.md), [0068](archive/0068-flags-appconfigdata.md) and [0094](archive/0094-business-lines-and-haiku-closures-flags.md).

## Context

Test systems are useful in dev and dangerous in prod. The kill switch and limits have to change in minutes, not wait for a release.

## Risks

A wrong flag puts a test system in prod, or switches off a check.

## Decision

There are two kinds of flag:

- **Deploy flags:** Terraform settings that decide what exists. They are `stubs`, `sandbox` and `standalone`. The plan fails if stubs are on in prod, or sandbox or standalone is on in a landing zone account.
- **Runtime flags:** AWS AppConfig settings, read fresh at every step. They cover each agent, alert type and business line, the rollout stage and the limits.

Runtime flags also follow these rules:

- **Changes:** through Git and the pipeline, with range checks and a gradual rollout.
- **Kill switch:** a manual GitHub workflow turns every agent off at once, and changes nothing else. Runs under way go to the analyst at their next step.
- **If AppConfig is down:** the last flags stand for up to 60 seconds, then the agents count as off. A new run goes to the analyst.

## Rationale

- When a deploy flag is off, its resources never exist.
- A flag change is a production change, so it gets the same control.
- The kill switch uses the pipeline's role, not a person's.

## Alternatives

- **The AppConfig Lambda extension:** harder to put in a container image, and the API needs nothing new.

## Implications

- A pull request has to follow a kill switch, or the next deploy turns the agents back on.
- The sandbox is written, but no environment uses it.
- Changing a limit needs a new release version. Switching something off doesn't.

## Review

Look at this again if someone needs to change a flag faster than the pipeline allows.

The flags are in [Technology](../spec/technology.md), and the steps are in the [runbook](../runbooks/kill-switch.md).
