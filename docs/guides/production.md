---
type: how-to
owner: product owner
status: current
last-reviewed: 2026-12-19
---

# Taking it to production

This repo is a blueprint for a fictional bank. Everything in it has been tested locally against stubs, a model double and mocked AWS providers, and nothing has been deployed. This guide is the path from here to agents that work real alerts. Most of the time goes on evidence and sign-offs, not code.

## 1. Fork it and make it yours

1. Copy the repo into your organisation as a **private** repo. Keep the history if you want the decision trail.
2. Read [the intent](../intent.md) and the [decision records](../decisions/README.md) with your financial crime, model risk and security teams. Where you disagree, write a new record that supersedes the old one.
3. Replace the fictional bank's AML program, typology guides and narrative guidance in `knowledge/` with your own, through your policy owner.

## 2. Get the landing zone ready

The app builds on what [landing-zones](https://github.com/euginevd/landing-zones) vends. Before the first deploy, the platform team needs to:

| Ask | Why | Decision |
| --- | --- | --- |
| Vend dev, test and prod for `aml-agents`, with the GitHub environment variables | The pipeline's cloud jobs skip themselves until they exist | 0040 |
| Publish the gateway and memory IDs as `GATEWAY_ID` and `MEMORY_ID` | Saves looking them up by name on every run | 0060 |
| Add the `execute-api` interface endpoint to the hub | The stub API is private; dev and test can't reach it without it | 0063 |
| Put Titan Text Embeddings v2 on the approved-model list (GR-13) | The knowledge base can't sync without it | 0064 |
| Vend a policy engine named `amla_<env>_syd_tools_policy` and attach it to the gateway, in `LOG_ONLY` first, then `ENFORCE` once dev shows no unexpected denials. Give the gateway role `GetPolicyEngine`, `AuthorizeAction` and `PartiallyAuthorizeActions` on it, and the deploy role policy management on it plus `InvokeGateway` on the gateway | Cedar enforced at the Gateway, outside this repo's code, in front of the check in the tools Lambda. Until it exists the pipeline writes no gateway policies | 0073 |
| Turn on CloudWatch Transaction Search in each account | Agent spans reach `aws/spans`, which online evaluation and the AgentCore Observability dashboards read | 0075 |
| Put the Opus judge (`au.anthropic.claude-opus-5-5-v1:0`) and the built-in evaluators' judge on the approved-model list (GR-13) | Online evaluation can't score without them | 0074 |
| Replicate the state bucket to Melbourne | Recovery of Terraform state if Sydney is lost | 0061 |
| Set the account-wide API Gateway logging role | Access logs on the stub API | 0069 |

## 3. Switch on the checks

The landing zone's checks are built but shipped as `.disabled` workflows in `.github/workflows/`. Rename each to switch it on, one at a time, and fix what it finds before the next:

1. `workflows.yml`: actionlint and zizmor on the workflows. Already clean.
2. `security.yml`: trivy, gitleaks and semgrep. Gitleaks needs `GITLEAKS_LICENSE` once the repo is in an organisation.
3. `policy.yml`: Checkov with the landing zone's CKV_LZ checks (already clean on `infra/`), then OPA guardrails and Checkov on a real plan. Bump `LZ_REF` when the landing zone's policies change.

Then protect `main`: require pull requests, the checks above and the `deploy` workflow's `checks` and `evals` jobs.

## 4. Deploy dev and test

Merging to main deploys dev, then test. In dev and test the bank's systems are stubs over synthetic data. Prove there, in order:

1. The images build and the runtimes start (`/ping`).
2. The money mule proof case runs end to end on Bedrock, through the stub case system.
3. `just eval` passes against Bedrock rather than the model double. This is the first real measure of model quality; expect to tune prompts, and remember every prompt change is a pull request that runs the golden set.
4. The kill switch drill: turn the agents off mid-run with the kill-switch workflow and check the run ends with the analyst ([runbook](../runbooks/kill-switch.md)).
5. Every alarm fires at least once, on purpose.
6. Online evaluation scores dev and test traces (decision 0074). Read a week of scores, and especially any tipping-off `Fail`, before relying on them as a drift signal.

## 5. Connect the real systems

Prod has no stubs. Each stub in `stubs/` has an OpenAPI contract; the bank's real core banking, customer and KYC, screening and case systems must meet the same contracts, or sit behind an adapter that does. Put their URLs in `infra/settings/prod.yaml` (the `*.bank.internal` placeholders today). Run the contract tests against each before the agents see it.

## 6. Switch on prod

1. Get sign-off from the model risk owner on the eval results from step 4, including the online judges, and from the AML/CTF compliance officer on the runbooks. Then set `online_evals: true` in `infra/settings/prod.yaml`, by pull request, so prod scores 10% of its traces.
2. Add required reviewers to the prod GitHub environment.
3. In `.github/workflows/deploy.yml`, remove `false &&` from the `deploy-prod` job, by pull request.
4. Start with the `rollout_stage` flag at `shadow` (its default): agents draft for live alerts, but analysts see a draft only after they've decided. Compare drafts with analysts' decisions before moving to `assisted`, with the compliance owner's approval.

## What this guide doesn't cover

Your own AUSTRAC obligations, privacy impact assessment, CPS 230 and CPS 234 evidence, and model risk policy. The design follows them as the spec reads them, but each bank answers for its own.
