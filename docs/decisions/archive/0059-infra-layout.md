# 0059. Terraform layout and settings

**Status:** Superseded by [0116](../0116-infrastructure.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec says each environment has its own settings file but not its format, and the template's .gitignore blocks .tfvars files.

## Decision

infra/ is one Terraform root that the pipeline plans and applies once per environment, with state at `<repo>/<env>.tfstate` in the vended state bucket. What differs by environment sits in infra/settings/<env>.yaml (deploy flags, retention, lock mode, concurrency, paging), which holds no secrets and so isn't a .tfvars file. Everything vended comes in as TF_VAR_* from the GitHub environment; the pipeline adds `commit`, and the eight mandatory tags reach every resource through the provider's default_tags. A check fails the plan if any tag is missing; preconditions enforce the deploy-flag guards (no sandbox or standalone in a landing zone account, no stubs in prod), that the tags' environment matches, and that the vended VPC and two subnets are there.

## Rationale

Closest to Platform 8 (Terraform written once, a small settings file and a state per environment) and to the landing zone's team-repo template, which applies `infra/` from one root.

## Implications

A `deploy_flags` variable can override the settings file's flags, so tests can prove the guards; the guards still apply. The sandbox gets environment `sbx`, the tagging standard's value. Terraform's provider lock file is ignored, as in landing-zones.
