# Taking it to production

This repo is a production-oriented reference implementation for a fictional bank. Everything in it has been tested locally against stubs, a model double and mocked AWS providers, and nothing has been deployed. This guide is the path from here to agents that work real alerts. Most of the time goes on evidence and sign-offs, not code.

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
| Done in landing-zones #201, #202 and #204 (decision aws/0023), live once the tenants re-pin: a policy engine `amla_<env>_syd_tools_policy` on the gateway, in `ENFORCE` in prod and `LOG_ONLY` in dev and test, with the gateway role allowed to use it. The deploy role writes policies but can't detach or relax the engine. Ask the platform team to set `ENFORCE` in dev and test once dev shows no unexpected denials | Cedar enforced at the Gateway, outside this repo's code, in front of the check in the tools Lambda. Prod won't plan without it, or with it in `LOG_ONLY` | 0073, 0081 |
| Done in landing-zones #202: Transaction Search in each account and region, 1% of spans indexed. Still to ask: a retention period for `aws/spans` | Agent spans reach `aws/spans`, which online evaluation and the AgentCore Observability dashboards read. Spans hold prompts and answers, so prod needs a set retention | 0075 |
| Done in landing-zones #202: the Opus judge was already approved (GR-13), and `amla-<env>-evaluations` may now call it without a VPC endpoint, since AgentCore Evaluations calls from the service. Built-in judges can't be listed: they run inside AWS's service, routed through the Asia Pacific geography (Tokyo, Seoul, Osaka, Mumbai, Hyderabad, Singapore, Sydney, Melbourne). The model risk owner decides whether that's acceptable before prod scores with them | Online evaluation can't score without them | 0074 |
| Put Claude Haiku, Sonnet and Opus on the approved-model list (default deny), and let tenants create application inference profiles held only to their `amla-<env>` name prefix and the cost tags. The one vended Sonnet profile `amla-<env>-syd` can then go | The app builds its own profile per model, `amla-<env>-syd-haiku`, `-sonnet` and `-opus`, and won't plan without the right to. Spend caps per profile come later | 0092 |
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
2. Write the version's release record from [releases/template.yaml](../../releases/template.yaml), and have security, model risk and compliance sign it (decision 0088). The prod deploy job refuses a setup no signed record names.
3. Add required reviewers to the prod GitHub environment.
4. In `.github/workflows/deploy.yml`, remove `false &&` from the `deploy-prod` job, by pull request.
5. Start with the `rollout_stage` flag at `shadow` (its default): agents draft for live alerts, but analysts see a draft only after they've decided. Compare drafts with analysts' decisions before moving to `assisted`, with the compliance owner's approval.

## Outstanding live dependencies and validation

Everything below is built or written down but has never run against AWS, a real model or the bank's systems. Each needs evidence before prod. The [control status](assurance-status.md) page says which controls these affect.

| Dependency or check | What proves it | Who |
| --- | --- | --- |
| The landing zone's asks in section 2, above all the policy engine in `ENFORCE` | The prod plan passes its preconditions; a tool call outside an agent's list is refused at the Gateway | Platform team |
| `bedrock:GuardrailIdentifier` holds with application inference profiles | In dev, a Converse call from an agent role without the guardrail is denied, and one with it succeeds | Platform team |
| Images build from the pinned base digests with hash-checked installs, and the runtimes start | `deploy.yml` builds; `/ping` answers | Product team |
| Real-model evaluation meets every bar in the [evaluation guide](evaluation.md) | `aml-evals --model bedrock` report, repeat runs, held-out set, analyst review | Model owner, model risk |
| The bank's case system binds approvals to the draft hash and analyst, keeps decisions single-use, honours shadow mode, and sets the SMR deadline | Contract tests against the stub's behaviour; a dev run with a forged approval refused | Bank case system owner |
| Each alarm fires once, including `decision-refused` and `smr-deadline-near` | Deliberate triggers in dev | Product team |
| Kill switch drill, including a flip just before Package and an AppConfig outage | The [runbook](../runbooks/kill-switch.md); runs end with the analyst | Product team |
| Recovery meets the [recovery criteria](recovery.md) | A fail-over or restore drill in test | Platform team |
| Spans in `aws/spans` hold customer data only where the privacy impact assessment allows | PIA sign-off, retention set by the landing zone | Privacy officer |
| The [regulatory alignment](regulatory.md) holds for the bank's own program | Compliance officer's review | AML/CTF compliance officer |

## What this guide doesn't cover

Your own AUSTRAC obligations, privacy impact assessment, CPS 230 and CPS 234 evidence, and model risk policy. The design follows them as the spec reads them ([regulatory alignment](regulatory.md)), but each bank answers for its own.
