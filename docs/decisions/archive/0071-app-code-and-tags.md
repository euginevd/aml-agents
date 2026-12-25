# 0071. App code amla and six mandatory tags

**Status:** Superseded by [0111](../0111-landing-zone.md), 25 December 2026. Accepted 20 December 2026.

Partly supersedes [0040](0040-vended-inputs.md) and [0060](0060-vended-ids.md) (names). Partly superseded by [0080](0080-app-roles.md) (roles and workload identities).

## Context

The landing zone moved to four-letter app codes from the CMDB and six mandatory tags (landing-zones decision 0060, #191 to #193). This app's code is now `amla`, so it vends accounts `amla-dev`, `amla-test` and `amla-prod`, and everything it names starts with `amla-`. The spec and decisions 0040 and 0060 still say `aml-agents`.

## Decision

Follow the landing zone. `local.app` is `amla`, so every vended name this repo looks up and every resource it builds starts with `amla-<env>`: roles `amla-<env>-agent-<name>`, gateway `amla-<env>-syd-tools`, profile `amla-<env>-syd`, memory `amla_<env>_syd_memory`, key `alias/amla-<env>`. The mandatory tags are `app-code`, `environment`, `owner`, `cost-centre`, `data-classification` and `criticality`; `repo` and `commit` are still stamped but no longer mandatory. The GitHub repo keeps its name.

## Rationale

The landing zone is the source of truth for names and tags. Looking up the old names would fail on the first plan against a vended account.

## Implications

Supersedes the names in decisions 0040 and 0060, and the account names in the spec and docs/intent.md, which change through their own owners. The CloudWatch metric namespace stays `aml-agents`, because it isn't a resource name.
