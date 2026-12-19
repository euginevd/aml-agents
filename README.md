<div align="center">

# aml-agents

**AI agents that triage anti-money laundering alerts and draft suspicious matter reports, on AWS Bedrock AgentCore.**<br>
The agents do the legwork. An analyst makes every decision.

[![Terraform](https://img.shields.io/badge/Terraform-1.17.3-844FBA?logo=terraform&logoColor=white)](infra/versions.tf)
[![AWS provider](https://img.shields.io/badge/aws-6.75.0-232F3E?logo=amazonwebservices&logoColor=white)](infra/versions.tf)
[![Tests](https://img.shields.io/badge/tests-398%20python%2C%2028%20terraform-2EA44F)](#test-it)
[![Evals](https://img.shields.io/badge/evals-500%20alerts%2C%2031%20red--team-2EA44F)](evals/)
[![Licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

[Why](#why) · [How it works](#how-it-works) · [What it builds](#what-it-builds) · [Layout](#layout) · [Test it](#test-it) · [Guides](#guides)

</div>

> [!NOTE]
> The bank is fictional, and so are its names, IDs, policies and data. A repo like this would normally be private. It's public so you can read it, run the tests and take what's useful.

## Why

Transaction monitoring at a bank raises far more alerts than its analysts can look into, and most turn out to be false positives. Analysts spend most of their time gathering evidence from several systems, while the reporting deadline runs.

This is how I'd build agents to take on that legwork: gather the evidence, draft the suspicious matter report (SMR), and leave the decision with the analyst. Nothing is lodged with AUSTRAC by the agents, and nothing they write reaches a customer.

## How it works

Every alert takes the same path, set by the workflow rather than by a model, so model risk and auditors can see what happened and why. Each agent uses its judgement inside its own step, with only the tools and data that step needs.

```mermaid
flowchart TD
  CS[Case system] -->|alert.assigned| IN[Intake]
  IN --> TR[Triage<br><sub>typology and evidence plan</sub>]
  TR --> INV
  subgraph INV[Up to three rounds, in parallel]
    DD[Diligence<br><sub>customer and KYC</sub>]
    TX[Transactions<br><sub>flows and maths as code</sub>]
    SC[Screening<br><sub>sanctions, PEP, media</sub>]
  end
  INV -->|leads for the next round| INV
  INV --> DR[Drafter<br><sub>recommendation and SMR narrative</sub>]
  DR --> CK[Checker<br><sub>facts and citations in code, then judgement</sub>]
  CK -->|fail, at most twice| DR
  CK --> PK[Case package]
  PK --> AN((Analyst))
  AN -->|approve, close or escalate| CS
  AN -.->|lodges the SMR by hand| AU[AUSTRAC Online]
  TR & INV & DR & CK -.->|any failure| MN[Manual package with a banner]
  MN --> AN
```

1. The case system assigns an alert, and its event starts a Step Functions run.
2. Triage names the likely typology and sets the evidence plan.
3. Diligence, Transactions and Screening investigate in parallel through AgentCore Gateway. Leads from one round, such as a linked party or an account the money reached, go to all three in the next, for up to three rounds.
4. The Drafter recommends an outcome and writes the narrative. The Checker matches every amount, date and citation against the findings in code, then judges completeness, tipping-off risk and consistency. A fail goes back to the Drafter twice at most.
5. The run pauses on a task token until the analyst approves, closes or escalates. An approval is tied to the exact draft they saw.

Every tool call is checked against a run grant (which customer, which accounts, which agent) and a Cedar policy, and written to an audit log under seven-year object lock. A kill switch, per-agent switches and per-alert-type switches are AppConfig flags read at every step, so they reach runs already going. If anything fails, the analyst still gets a package, marked for manual work.

## What it builds

The accounts, network, agent roles, workload identities, gateway, memory, KMS key and state bucket come from [landing-zones](https://github.com/euginevd/landing-zones), which vends them by name. This repo looks them up and builds the app on top, in Sydney, with copies in Melbourne.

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

## Layout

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

## Test it

You need Python 3.12 with [uv](https://docs.astral.sh/uv/), [just](https://just.systems), Node 22 and Terraform 1.17.3. No AWS account is needed: the agents run on a model double, the bank's systems are stubs over synthetic data, and Terraform is tested against mocked providers.

```sh
git clone https://github.com/euginevd/aml-agents.git && cd aml-agents
uv sync
just check   # lint, format, types, generated files, terraform fmt and validate
just test    # pytest, the web app's tests and terraform test
just eval    # 500 golden alerts and 31 red-team cases through the real workflow (about two minutes)
just demo    # the money mule proof case, from assignment to an SMR file
just stubs   # the stub bank and case system web app on http://127.0.0.1:8100
```

`just demo scenario=rpt_fp_business decision=close` runs a false positive instead. `just plan` is for the pipeline: it needs the landing zone's plan role.

The evals prove the plumbing and the controls in code, not model quality: the model double's rules were written against the generator's scenarios. The same gate runs on Bedrock once the pipeline does.

> [!IMPORTANT]
> This code has not been deployed. The tests show it's consistent and that its controls refuse what they should, but not how the agents perform on a real model or on real alerts. The [production guide](docs/guides/production.md) covers what to replace, test and prove first.

## Guides

| Read | For |
| --- | --- |
| [Intent](docs/intent.md) | What this is for, and the rules it keeps. Everything else follows it |
| [Decision records](docs/decisions/README.md) | 70 decisions, including every place the spec was silent |
| [Spec](docs/spec/) | Agents, data, platform, security, assurance and operations |
| [Runbooks](docs/runbooks/README.md) | Kill switch, roll back, replay, suspected injection or tipping-off, fail-over and more |
| [Production guide](docs/guides/production.md) | Taking it from here to a live bank |
| [Changelog](CHANGELOG.md) | What each build phase did |

## Licence

[MIT](LICENSE)
