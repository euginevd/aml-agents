<div align="center">

# aml-agents

**AI agents that triage anti-money laundering alerts and draft suspicious matter reports, on AWS Bedrock AgentCore.**<br>
The agents do the legwork. An analyst makes every decision.

[![Terraform](https://img.shields.io/badge/Terraform-1.17.3-844FBA?logo=terraform&logoColor=white)](infra/versions.tf)
[![AWS provider](https://img.shields.io/badge/aws-6.75.0-232F3E?logo=amazonwebservices&logoColor=white)](infra/versions.tf)
[![Tests](https://img.shields.io/badge/tests-398%20python%2C%2028%20terraform-2EA44F)](#engineering-assurance)
[![Evals](https://img.shields.io/badge/evals-500%20alerts%2C%2031%20red--team-2EA44F)](evals/)

[How it works](#how-it-works) · [What it builds](#what-it-builds) · [Assurance](#engineering-assurance) · [Status](#status) · [Production guide](docs/guides/production.md)

</div>

> [!NOTE]
> The bank is fictional, and so are its names, IDs, policies and data. A repo like this would normally be private. It's public so you can read it, run the tests and take what's useful.

## About this reference

Transaction monitoring at a bank raises far more alerts than its analysts can look into, and most turn out to be false positives. Analysts spend most of their time gathering evidence from several systems, while the reporting deadline runs.

This is how I'd build agents to take on that legwork: gather the evidence, draft the suspicious matter report (SMR), and leave the decision with the analyst. Nothing is lodged with AUSTRAC by the agents, and nothing they write reaches a customer. It runs on what [landing-zones](https://github.com/euginevd/landing-zones) vends to the app code `amla`, and never rebuilds it.

## Start here

| You are | Read first |
| --- | --- |
| In AML compliance or model risk | The [intent](docs/intent.md), then the [agents spec](docs/spec/agents.md) and the [assurance spec](docs/spec/assurance.md) |
| An engineer | [AGENTS.md](AGENTS.md), the [quick start](#quick-start) and the [decision records](docs/decisions/README.md) |
| In security, risk or audit | The [security spec](docs/spec/security.md), the [Cedar policy](policies/cedar/) and the [runbooks](docs/runbooks/README.md) |
| Taking it to production | The [production guide](docs/guides/production.md) |

## Quick start

You need Python 3.12 with [uv](https://docs.astral.sh/uv/), [just](https://just.systems), Node 22 and Terraform 1.17.3. `just` is a small command runner: the `justfile` at the root holds every command this repo uses, so you don't need to remember the long forms. Install it with `uv tool install rust-just`, `brew install just` or `winget install Casey.Just`, then run `just` on its own to list the recipes. No AWS account is needed: the agents run on a model double, the bank's systems are stubs over synthetic data, and Terraform is tested against mocked providers.

```sh
git clone https://github.com/euginevd/aml-agents.git && cd aml-agents
uv sync
just demo    # the money mule proof case, from assignment to an SMR file
just stubs   # the stub bank and case system web app on http://127.0.0.1:8100
```

`just demo scenario=rpt_fp_business decision=close` runs a false positive instead.

Every recipe:

| Recipe | What it does |
| --- | --- |
| `just check` | Lint, format, types, generated files, `terraform fmt` and `validate`, and the role check |
| `just test` | pytest, the web app's tests and `terraform test` on mocked providers |
| `just eval` | Scores the agents against 500 golden alerts and 31 red-team cases |
| `just generate` | Rebuilds the flag files and the Gateway's tool schema |
| `just data` | Writes the synthetic bank to `data/out` (`seed=` to change it) |
| `just demo` | Runs one synthetic alert through the real workflow and agents on this machine |
| `just stubs` | The stub bank and case system web app on http://127.0.0.1:8100 |
| `just new-role <name> <service>` | Scaffolds an IAM role in `infra/role-<name>.tf`, inside the vended boundary ([Adding an IAM role](infra/README.md#adding-an-iam-role)) |
| `just plan` | Pipeline only: plans an environment with the vended plan role |

## How it works

<p align="center">
  <img src="docs/images/workflow.svg" alt="How an alert flows: assigned, triage, investigate in up to three rounds, draft, check with up to two retries, then the analyst decides; guarded by scoped tools, Bedrock Guardrails, the kill switch, a manual path and the audit record" width="100%">
</p>

Every alert takes the same path, set by the workflow rather than by a model, so model risk and auditors can see what happened and why. Each agent uses its judgement inside its own step, with only the tools and data that step needs.

1. The case system assigns an alert, and its event starts a Step Functions run.
2. Triage names the likely typology and sets the evidence plan.
3. Diligence, Transactions and Screening investigate in parallel through AgentCore Gateway. Leads a tool returns in one round, such as a linked party or an account the money reached, go to all three in the next, for up to three rounds.
4. The Drafter recommends an outcome and writes the narrative. The Checker matches every amount, date and citation against the findings in code, then judges completeness, tipping-off risk and consistency. A fail goes back to the Drafter twice at most.
5. The run pauses on a task token until the analyst approves, closes or escalates. An approval is tied to the exact draft they saw.

Every tool call is checked against a run grant (which customer, which accounts, which agent) and a Cedar policy, and written to an audit log under seven-year object lock. A kill switch, per-agent switches and per-alert-type switches are AppConfig flags read at every step, so they reach runs already going. If anything fails, the analyst still gets a package, marked for manual work.

## What it builds

<p align="center">
  <img src="docs/images/architecture.svg" alt="What it builds: one AWS account per environment, amla-dev, amla-test and amla-prod in Sydney. The landing zone vends the permissions boundary, a private VPC, AgentCore Gateway, memory, the inference profile, the KMS key and the state bucket; this repo builds the six agents with their roles and workload identities, tools, workflow, intake, run grants, guardrails and prompts, knowledge, flags, records and operations, with Melbourne copies of the records and images" width="100%">
</p>

The accounts, network, permissions boundary, gateway, memory, KMS key and state bucket come from the landing zone, looked up by name. This repo builds the app on top, in Sydney, with copies in Melbourne, including every IAM role and each agent's workload identity, all inside the vended boundary (decision 0080).

| Part | AWS |
| --- | --- |
| Six agents | One AgentCore Runtime each, on the vended roles and subnets. Triage on Claude Haiku, the Checker on Claude Opus, the rest on Claude Sonnet, all through Australian inference profiles |
| Guardrails and prompts | A Bedrock guardrail per agent; prompts versioned in Bedrock Prompt Management |
| Tools | Nine read-only tools in one Lambda, as an MCP target on the vended AgentCore Gateway, with Cedar policy and run grants |
| Knowledge | A Bedrock knowledge base over the AML program, typology guides and AUSTRAC guidance, on S3 Vectors |
| Workflow | Step Functions with a Lambda per step, an EventBridge intake bus, and a DynamoDB table of run grants |
| Flags | AppConfig feature flags, validated against a schema, and a kill switch run from the Actions tab |
| Records | An audit bucket under seven-year object lock and an artefacts bucket, both replicated to Melbourne; ECR replicated too |
| Operations | Alarms for every signal in the operations spec, a dashboard, an SMR deadline watch and nine runbooks |
| Stubs | In dev and test only: the bank's systems over synthetic data, behind a private API |
| Pipeline | Checks, tests and evals on every change; dev then test on main; prod wired but switched off |

The six agents and their tools:

| Agent | Does | Tools |
| --- | --- | --- |
| Triage | Names the typology and sets the evidence plan | Knowledge base |
| Diligence | Customer due diligence | customer_lookup, linked_parties |
| Transactions | Follows the money; the maths runs as code | account_lookup, transaction_query, transaction_summary, trace_flow |
| Screening | Sanctions, PEP and adverse media | screen_party, screen_counterparty, media_search |
| Drafter | Recommends an outcome and writes the SMR narrative or closure reason | Knowledge base |
| Checker | Checks the draft before an analyst sees it | None: it reads only the findings and the draft |

## Repository structure

| Folder | What it holds |
| --- | --- |
| [`app/`](app/) | The app: `agents/` (prompt, config and code per agent), `runtime/`, `workflow/`, `tools/` and `shared/` |
| [`infra/`](infra/) | Terraform, one state per environment, with `terraform test` on mocked providers |
| [`policies/`](policies/) | Cedar policy for tool calls, and each agent's guardrail |
| [`knowledge/`](knowledge/) | The AML program, typology guides and AUSTRAC guidance the agents search |
| [`schemas/`](schemas/) | The handoff, case package and SMR schemas |
| [`flags/`](flags/) | Flag definitions, per-environment values and the kill switch |
| [`evals/`](evals/) | The release gate: the golden set, scorers and red-team cases |
| [`tests/`](tests/) | Unit, contract, integration and pipeline tests |
| [`stubs/`](stubs/) | Stand-ins for the bank's systems and the case system web app, and the model double |
| [`data/`](data/) | The synthetic bank generator |
| [`docs/`](docs/) | [Intent](docs/intent.md), [decisions](docs/decisions/README.md), [spec](docs/spec/), [runbooks](docs/runbooks/README.md), [guides](docs/guides/) and [lessons](docs/lessons.md) |
| [`AGENTS.md`](AGENTS.md) | Rules for coding agents |

## Engineering assurance

Every change runs the same three gates, locally and in CI:

```sh
just check   # lint, format, types, generated files, terraform fmt and validate
just test    # pytest, the web app's tests and terraform test on mocked providers
just eval    # 500 golden alerts and 31 red-team cases through the real workflow (about two minutes)
```

Some of what they prove: a payment reference that tells the agents to close the alert changes nothing, an agent can't read a customer outside its alert or name one as a lead, no agent can save, close or lodge, a cited amount that isn't in the source record fails the draft, and every failure still reaches the analyst.

The evals prove the plumbing and the controls in code, not model quality: the model double's rules were written against the generator's scenarios. The same gate runs on Bedrock once the pipeline does.

> [!IMPORTANT]
> This code has not been deployed. The tests show it's consistent and that its controls refuse what they should, but not how the agents perform on a real model or on real alerts. The [production guide](docs/guides/production.md) covers what to replace, test and prove first.

## Status

| | |
| --- | --- |
| Built | All nine build phases, tested locally with mocked providers, stubs and synthetic data |
| Switched off on purpose | The prod deploy job, and the landing zone's policy checks shipped as `.disabled` workflows ([production guide](docs/guides/production.md)) |
| Not done | Deployment, the bank's real systems, and evals on a real model |
| Next | The landing zone's asks in the [production guide](docs/guides/production.md), then a first deploy to dev. See the [changelog](CHANGELOG.md) |

## Architecture documentation

| Document | What it covers |
| --- | --- |
| [Intent](docs/intent.md) | What this is for, and the rules it keeps. Everything else follows it |
| [Spec](docs/spec/) | Agents, data, platform, security, assurance and operations |
| [Decision records](docs/decisions/README.md) | Every choice, including each place the spec was silent |
| [Runbooks](docs/runbooks/README.md) | Kill switch, roll back, replay, suspected injection or tipping-off, fail-over and more |
| [Production guide](docs/guides/production.md) | Taking it from here to a live bank |
| [Lessons](docs/lessons.md) | What went wrong, so it doesn't again |
| [Diagrams](docs/images/README.md) | The draw.io sources and how to edit them |

---

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Changelog](CHANGELOG.md)
