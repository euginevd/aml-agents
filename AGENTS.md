# Agent rules

Rules for every AI coding agent working in this repo. People follow the same rules.

## From the landing zone

- Infrastructure goes in `infra/`, app code in `app/`. Every resource carries the eight mandatory tags.
- Use the landing zone's blueprints and modules; don't create networks, IAM users or public endpoints.
- Never commit secrets, `.tfvars` with real values, or state.
- Changes reach the cloud only through the pipeline. Don't run `terraform apply` yourself.

## This repo's own

- Never put test data or stubs inside `app/`. Synthetic data goes in `data/`, stub bank systems in `stubs/`, and tests in `tests/`.
- Every agent change needs passing evals.
- Prompts are only changed by pull request.
