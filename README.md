<div align="center">

# aml-agents

**AI agents that triage anti-money laundering alerts and draft suspicious matter reports, on AWS Bedrock AgentCore.**<br>
The agents do the legwork. An analyst makes every decision.

[![Licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

[Why](#why) · [How it works](#how-it-works) · [What it builds](#what-it-builds) · [Layout](#layout) · [Test it](#test-it) · [Guides](#guides)

</div>

## Why

Transaction monitoring at a bank raises far more alerts than its analysts can look into, and most turn out to be false positives. Analysts spend most of their time gathering evidence from several systems, while the reporting deadline runs.

This is how I'd build agents to take on that legwork: gather the evidence, draft the suspicious matter report (SMR), and leave the decision with the analyst.

The bank is fictional, and so are its names, policies and data. A repo like this would normally be private. I've made it public so you can read it and take what's useful.

## How it works

Coming with the build: the path from alert to analyst decision, with a diagram.

## What it builds

Coming with the build: the six agents, the workflow that runs them, and the AWS resources underneath. The accounts and guardrails come from [landing-zones](https://github.com/euginevd/landing-zones).

## Layout

| Folder | What it will hold |
| --- | --- |
| [`app/`](app/) | The app itself: `agents/`, `workflow/`, `tools/` and `shared/` code |
| [`infra/`](infra/) | Terraform, one state per environment |
| [`policies/`](policies/) | Which agent may call which tool, and each agent's guardrails profile |
| [`knowledge/`](knowledge/) | Policy and typology guides the agents can search |
| [`schemas/`](schemas/) | Handoff and SMR schemas |
| [`flags/`](flags/) | Feature flag definitions |
| [`evals/`](evals/) | What gates each release: `cases/`, `scorers/` and `red-team/` |
| [`tests/`](tests/) | Unit, contract and integration tests |
| [`stubs/`](stubs/) | Stand-ins for the bank's systems |
| [`data/`](data/) | Synthetic data generator |
| [`docs/`](docs/) | Intent, `decisions/`, `spec/`, `runbooks/` and `guides/` |
| [`AGENTS.md`](AGENTS.md) | Rules for coding agents |

## Test it

Coming with the build: the commands to run the tests and evals.

## Guides

Start with [the intent](docs/intent.md), which links to the full spec.

## Licence

[MIT](LICENSE)
