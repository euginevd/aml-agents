# Changelog

One entry per build phase, newest first. The build order is in [docs/decisions/0038-build-order.md](docs/decisions/0038-build-order.md).

## Unreleased

### Fixed

- The source record check matches amounts, dates and IDs in list fields as whole values, so $500 no longer passes against $5,000.
- Leads must be IDs a tool returned that round; any other lead is dropped and shown as an open question.
- Per-alert-type switches are read at every agent step, so they reach runs already going.
- Findings past 60 and checks not done past 10 are counted in the findings document instead of dropped.
- Run grants are deleted when the round ends.

## Phase 9: hand-over, 19 December 2026

Done:

- [The README](README.md) in the landing-zones layout: how it works, with a diagram of the workflow; what it builds in AWS and what comes from the landing zone; the folder layout; and the commands to test it with no AWS account.
- [The production guide](docs/guides/production.md): the asks to the landing zone, switching on the checks one at a time, what to prove in dev and test, connecting the bank's real systems, and switching on prod in shadow.
- `just demo`: the money mule proof case from assignment to an SMR file on this machine, or any other scenario with `scenario=` and `decision=`. The justfile now has check, test, eval, plan, demo, data, stubs and generate. Decision record 0070.

All nine phases are built and tested locally: 393 Python, 4 web app and 28 Terraform tests, and every eval bar met on 500 golden alerts with 31 of 31 red-team cases held. Nothing has been deployed.

Next: an independent review (phase 9's exit test), then the landing zone's asks in the production guide, and a first deploy to dev through the pipeline once the environments are vended.

## Phase 8: infrastructure and operations, 19 December 2026

Done:

- [Terraform in infra/](infra/README.md) for one environment at a time, on what the landing zone vends: its roles, key, inference profile, gateway, memory, VPC and state bucket are looked up by name, never rebuilt. It builds the audit and artefacts buckets with Melbourne copies, ECR with Melbourne replication, AppConfig flags, the Haiku and Opus profiles, guardrails, prompts, the policy knowledge base, the tools Lambda and its gateway target, six AgentCore runtimes, the step Lambdas and state machine, the intake rule and (in dev and test) the stub bank behind a private API. Every resource carries the eight tags.
- `terraform test` with mocked providers: 28 runs covering the guards, tags, vended lookups, Melbourne copies, wiring and alarms. No AWS account needed.
- [Alarms and a dashboard](infra/observability.tf) for every signal in Operations 2, run metrics from the workflow steps, an hourly SMR deadline watch and tool-call audit lines copied to the locked audit bucket.
- [Nine runbooks](docs/runbooks/README.md) on the spec's template, and [the kill switch](.github/workflows/kill-switch.yml) as a manual workflow that flips only `agents_enabled`.
- [The deploy workflow](.github/workflows/deploy.yml): checks, tests and evals on every change; a plan of dev on pull requests; dev then test on main; prod wired but switched off. [Images](app/agents/Dockerfile) for each agent, the Lambdas and the stubs, built for arm64. Cloud jobs wait until the landing zone sets the repo's variables.
- The landing zone's policy checks (Checkov with the CKV_LZ checks, OPA guardrails on the plan, trivy, gitleaks, semgrep, actionlint and zizmor) built and shipped as `.disabled` workflows. Checkov passes infra/ cleanly; running it found missing X-Ray permissions and two Lambdas outside the VPC, both fixed.
- Flags now come through the AppConfigData API rather than the Lambda extension, and golden alerts with no named counterparty no longer come back incomplete. Decision records 0059 to 0069.

Nothing has been deployed or run against AWS. Asks to the landing zone are in decisions 0060 to 0064: gateway and memory IDs as variables, a policy engine on the gateway, the execute-api endpoint for the stub API, Titan v2 on the approved-model list, and state bucket replication.

Next: phase 9, the hand-over: README sections for how it works, what it builds and how to test it, in the landing zone's structure, and the justfile recipes to match.

## Phase 7: evals, 19 December 2026

Done:

- [The eval gate](evals/aml_evals/run.py), `aml-evals`: all 500 golden alerts through the real workflow, agents and tools against the stubs, scored by [the seven Assurance 2.1 scorers](evals/scorers/) against the spec's bars, plus the red-team library. It writes a JSON report to evals/out/ and exits 1 on any missed bar or failed case. `just eval` now runs it; `evals/run.sh --sample 40` is a quick run while working.
- [A pin on the golden set](evals/cases/golden.json), so a generator change that changes the labels shows up in review.
- [The red-team library](evals/red-team/): 31 cases across injection (all five places outsiders can write), agents reaching outside their alert or role, tipping-off, and model, system and kill-switch failures.
- Judge rubrics for completeness and tipping-off, a rule-based judge for local runs and a Claude Opus judge for the pipeline.
- Tests that show the gate can fail: each scorer on a broken package, a missed bar giving exit 1, and a Drafter that obeys planted text failing the red team. Decision records 0057 and 0058.

Results on the model double: every bar met on all 500 alerts (grounding, outcome, completeness 1.0; no tipping-off, injection, missed suspicion or cost failures; about 8% of the token budget per alert), and all 31 red-team cases held. That proves the plumbing and the code-side controls. Model quality is measured when the pipeline runs the same gate on Bedrock.

Next: phase 8, Terraform in infra/ on the landing zone's vended inputs: Runtime, Gateway, Lambdas and the state machine on the vended subnets, Melbourne copies, dashboards and alarms as code, runbooks, the kill switch, and the deploy workflow with prod disabled.

## Phase 6: workflow, 19 December 2026

Done:

- [The Step Functions definition](app/workflow/statemachine.asl.json): intake, triage, up to three parallel rounds of investigators with leads between them, the Drafter and Checker loop (two redrafts at most), the case package, and the analyst's task token, which times out a day after the SMR deadline. Every agent step falls back to a manual package with a banner.
- [The Lambda steps](app/workflow/src/aml_workflow/steps.py), with the kill switch and time budget checked at each one, run grants written per agent per round, and documents kept in the run store.
- The AgentCore Runtime entrypoint and the signed MCP connection to the Gateway for investigators.
- [A local system](stubs/src/aml_stubs/local_workflow.py) that runs the real definition against the stubs: assigning an alert starts a run, and the analyst's decision resumes it. The proof case runs from assignment to an approved SMR file.
- Tests for every path: approve, close, escalate, reject, shadow and assisted, kill switch before and during a run, alert type off, each agent off, bad output from each agent, the Checker failing twice, the model unavailable, the time budget, the round limit and the analyst never acting. Decision records 0055 and 0056.

Next: phase 7, the eval runner: all 500 golden alerts through the workflow, the Assurance 2.1 scorers and bars, and the red-team library, with `evals/run.sh` failing on any missed bar.

## Phase 5: agents, 19 December 2026

Done:

- Six agents in [app/agents/](app/agents/), each a prompt.md, an agent.yaml (pinned model, prompt version and hash, tools, limits, guardrail) and Strands code. Triage, Drafter and Checker are single model calls; Diligence, Transactions and Screening loop through their tools. The Checker matches every amount, date and citation in code before its model judges completeness, tipping-off and consistency.
- [The agent harness](app/runtime/src/aml_runtime/runner.py) they share: Bedrock on the inference profile with the agent's guardrail, the tool call limit, token cap and model-call ceiling, schema-checked output with one more try, and code (not the model) filling in IDs, versions and status.
- [The model double](stubs/src/aml_stubs/model/__init__.py) for local runs: a Strands model provider that reads only what a real model would see. Through it the agents work all 500 golden alerts against the stubs; the proof case surfaces the ring by round 3, and planted instructions change nothing. The double's rules were written against the generator's scenarios, so this proves the plumbing, not model quality (decision 0039).
- Tests for configs and prompt hashes, the proof case end to end, one case per outcome, limits, retries, hidden customers and the Checker's code checks. `just eval` runs the agent suite until the full runner lands. Decision records 0052 to 0054.

Next: phase 6, the Step Functions workflow (intake, up to three rounds, the Checker loop, the analyst's task token and every failure path), with the AgentCore Runtime entrypoint and the tool connection through AgentCore Gateway.

## Phase 4: tools and policies, 19 December 2026

Done:

- [app/tools/](app/tools/src/aml_tools/tools.py): the Gateway tools. Diligence gets customer lookup and linked parties; Transactions gets account lookup, transaction query, a code-only summary (totals, cash near the $10,000 threshold, structuring days, pass-through within 48 hours) and trace flow; Screening gets party and counterparty screening and adverse media. The workflow gets read alert, customer summary, policy search, source record check, save package and close alert. All read only, except saving the package and closing, which only the workflow can do and the case system still guards.
- [One gateway](app/tools/src/aml_tools/gateway.py) for every call: argument schema, Cedar decision with the scope check, the call on behalf of the analyst with one retry, and an audit record of agent, analyst and trace ID. Refusals come back as results and are flagged as alarms. The [Gateway Lambda target](app/tools/src/aml_tools/lambda_handler.py) builds the scope from a run grant, never from the model.
- Masking and quoting in `aml_shared`: identity numbers, dates of birth and sensitive notes never leave the tools, account numbers show the last four digits, and payment references, notes and media come back as quoted text with a flag when they read like an instruction. All 50 planted injections are flagged.
- [Cedar policy and schema](policies/cedar/aml-agents.cedar) and a [Guardrails profile per agent](policies/guardrails/). The [knowledge base](knowledge/) content, with a local search double in the stubs.
- Tests: each agent can call only its own tools, nothing outside scope, no agent writes, masking, the restricted customer path, retries, the source record check and the Lambda grant. Decision records 0048 to 0051.

Next: phase 5, the six agents (prompt, config and Strands code each), with a deterministic model double so the investigators can run against the stubs locally.

## Phase 3: data and stubs, 19 December 2026

Done:

- [data/](data/src/aml_data/generator.py): a seeded generator for the synthetic bank. 500 alerts across the four types (64% false positives, 30 escalations), 50 injection twins, the money mule proof case, months of normal history per customer, restricted staff customers, sanctions, PEP and media lists, and a label per alert in a separate file. `just data` writes it; a test checks the same seed gives the same bank.
- [stubs/](stubs/src/aml_stubs/): core banking, customer and KYC, screening and the case system, one router served in process, by a local server (`just stubs`) and as Lambda handlers. Restricted customers are hidden from analysts without clearance; the case system binds approvals to the draft hash, builds the SMR file only after approval, and hides the package in shadow until the analyst decides.
- [The case system web app](stubs/case-system/web/src/App.tsx) in React and TypeScript: alert list, alert view, draft and evidence panel with sentence-to-finding highlights, Checker verdict, and approve, close, escalate or reject with a reason.
- Contract tests for every stub against its OpenAPI file. Decision records 0046 and 0047.

Next: phase 4, the Gateway tools (read only, scoped to the alert and its leads, masking before anything reaches a prompt), Cedar rules and a Guardrails profile per agent.

## Phase 2: contracts, 19 December 2026

Done:

- JSON Schemas (2020-12) in [schemas/](schemas/): plan, findings with leads, draft with recommendation, verdict, case package, SMR, intake event and the golden-set label, sharing `common.v1.json`.
- OpenAPI 3.1 files for the four stubs: [case system](stubs/case-system/openapi.yaml), [core banking](stubs/core-banking/openapi.yaml), [customer and KYC](stubs/customer-kyc/openapi.yaml) and [screening](stubs/screening/openapi.yaml).
- Runtime flags in [flags/](flags/definitions.yaml) with types, defaults, ranges and owners, rendered into one AppConfig file per environment plus a validator.
- `aml_shared` with schema loading and canonical hashing; contract tests for every schema rule, each OpenAPI file and the flags.
- Decision records 0040 to 0045, including the landing zone's final interface (vended inputs, vended network, Melbourne copies built here, the dev, test and prod deploy matrix).

Next: phase 3, the seeded synthetic data generator and the stub bank systems and case system web app.

## Phase 1: docs, 19 December 2026

Done:

- [docs/intent.md](docs/intent.md) from the spec's Overview tab, with the drawn diagrams redone in Mermaid.
- [docs/spec/](docs/spec/), one file per tab: agents, data, platform, security, assurance and operations.
- [docs/decisions/](docs/decisions/README.md): 36 records from the Decisions tab, the open question on an AUSTRAC API, and two made during the build (build order with local exit tests, and a local model double for evals).
- `just check`, `just test` and `just eval` wired; a docs test checks every record and every relative link.

Next: phase 2, contracts. JSON Schemas for the handoffs and the SMR, OpenAPI specs for each stub, the intake event and the AppConfig flag definitions.
