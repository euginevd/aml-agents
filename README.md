<div align="center">

# aml-agents

**A production-oriented reference implementation of AI agents that gather evidence on anti-money laundering alerts and draft suspicious matter reports, on Amazon Bedrock AgentCore.**<br>
The agents do the legwork. An analyst makes every decision.

[![Terraform](https://img.shields.io/badge/Terraform-1.17.3-844FBA?logo=terraform&logoColor=white)](infra/versions.tf)
[![AWS provider](https://img.shields.io/badge/aws-6.75.0-232F3E?logo=amazonwebservices&logoColor=white)](infra/versions.tf)
[![Tests](https://img.shields.io/badge/tests-506%20python%2C%2034%20terraform-2EA44F)](#assurance)
[![Evals](https://img.shields.io/badge/local%20evals-500%20alerts%2C%2035%20red--team-2EA44F)](docs/guides/evaluation.md)
[![Deployed](https://img.shields.io/badge/deployed-no-lightgrey)](docs/guides/assurance-status.md)

[The problem](#the-problem) · [Architecture](#architecture) · [Decision boundary](#where-the-agents-stop) · [Trust boundaries](#trust-boundaries) · [Sample output](#what-an-analyst-gets) · [Status](#status) · [Quick start](#quick-start)

</div>

> [!NOTE]
> The bank is fictional, and so are its names, IDs, policies and data. Nothing here has been deployed, run on a real model or validated against real bank systems, and nothing here claims regulatory compliance. It's public so you can read it, run the tests and take what's useful.

## The problem

Transaction monitoring at a bank raises far more alerts than its analysts can look into, and most turn out to be false positives. Analysts spend most of their time gathering evidence from several systems while the AUSTRAC reporting deadline runs: three business days from forming a suspicion for most suspicious matter reports (SMRs), 24 hours for terrorism financing.

This repo shows how I'd build agents to take on that legwork: gather the evidence, draft the SMR or the closure reason, check the draft against the source records, and hand the lot to an analyst who decides. It runs on what [landing-zones](https://github.com/euginevd/landing-zones) vends to the app code `amla`, and never rebuilds it.

## Architecture

<p align="center">
  <img src="docs/images/overview.svg" alt="AML agents: platform overview. 1 Governed delivery: the first workload vended through ServiceNow; all subsequent infrastructure and agent changes follow request, vend accounts, pull request, checks and evals, review and merge, and a keyless deploy through OIDC. 2 AWS workload accounts amla-dev, amla-test and amla-prod, built in Sydney with copies in Melbourne: the account, private VPC, agent roles, AgentCore Gateway, inference profile and KMS key vended by the landing zone; six agents on AgentCore Runtime, nine read-only tools with Cedar policy and run grants, a knowledge base, the workflow, guardrails, prompts, flags, the audit record, images, alarms and Melbourne copies built here, under the landing zone's guardrails. 3 Secure by design, with security controls enforced outside the model; an analyst makes every case disposition decision. 4 The bank's systems and people, reached only through the Gateway" width="100%">
</p>

The accounts, network, permissions boundary, gateway, KMS key and state bucket come from the landing zone, looked up by name. The landing zone also vends AgentCore Memory; the agents don't use it, so nothing carries from one case to the next (decision 0081). This repo builds the app on top, in Sydney, with copies in Melbourne, including every IAM role and each agent's workload identity, all inside the vended boundary (decision 0080).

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

## How an alert flows

<p align="center">
  <img src="docs/images/workflow.svg" alt="AML agents: alert workflow. The case system assigns an alert; a deterministic Step Functions workflow runs intake, triage, three investigators in parallel for up to three rounds with read-only tools through AgentCore Gateway, the Drafter and the Checker, then hands the case package to the analyst, who approves and lodges, closes or escalates. Whatever fails, the alert still reaches the analyst on the manual path, and every run document goes to the audit bucket under a seven-year lock." width="100%">
</p>

Every alert takes the same path, set by the workflow rather than by a model, so model risk and auditors can see what happened and why. Each agent uses its judgement inside its own step, with only the tools and data that step needs.

1. The case system assigns an alert, and its event starts a Step Functions run.
2. Triage names the likely typology and sets the evidence plan.
3. Diligence, Transactions and Screening investigate in parallel through AgentCore Gateway. Leads a tool returns in one round, such as a linked party or an account the money reached, go to all three in the next, for up to three rounds.
4. The Drafter recommends an outcome and writes the narrative. The Checker matches every amount, date and citation against the findings in code, then judges completeness, tipping-off risk and consistency. A fail goes back to the Drafter twice at most.
5. The run pauses on a task token until the analyst approves, closes or escalates. An approval is tied to the exact draft they saw.

Every tool call is checked against a run grant (which customer, which accounts, which agent) and a Cedar policy, and written to an audit log under seven-year object lock. A kill switch, per-agent switches and per-alert-type switches are AppConfig flags read at every step, so they reach runs already going. If anything fails, the analyst still gets a package, marked for manual work.

## Where the agents stop

| The agents can | The agents can't |
| --- | --- |
| Read the bank's records for the customers and accounts in the alert, and leads a bank system returned | Read any customer outside the alert, or widen scope from free text |
| Recommend lodge, close or escalate, with every factual sentence citing a finding | Save, close, lodge or escalate anything. Every tool is read-only |
| Flag what they couldn't check | Move the SMR deadline. The case system sets it when the alert is raised |
| Draft wording for an SMR | Contact a customer or write anything a customer will see |

The analyst approves, closes or escalates in the case system. An approval only counts if it names the alert, the analyst the alert is assigned to, and the hash of the exact draft they saw, and it's used once. Anything else is refused, audited and alarmed. Lodging with AUSTRAC is done by hand. See the [regulatory guide](docs/guides/regulatory.md) for deadlines, tipping-off, privacy and retention.

## Trust boundaries

<p align="center">
  <img src="docs/images/trust.svg" alt="AML agents trust boundaries: four lines from untrusted bank records to the analyst's decision. For each, what crosses, the controls in code or IAM that hold it, what they restrict and the residual risk. A planted instruction that gets past the guardrail can still sway a recommendation, and a wrong conclusion can be drawn from true facts, so human review is the final decision gate. Every model call has three separate controls: private network, model authorisation and a mandatory Bedrock Guardrail. Customer data: what the agents read, where it stays (Australian processing, bank-managed KMS keys), how long it is kept, and what is excluded from model inputs" width="100%">
</p>

Anything a customer or a third party can write (payment references, KYC notes, adverse media) is untrusted, and so is anything a model writes. Each line in the diagram has a control in code or IAM that doesn't depend on the model behaving. None of them stops every attack on its own: a planted instruction that gets past the guardrail can still sway a recommendation. That's why every finding links to its record, the Checker's fact and citation checks run as code, and the analyst decides. The [security spec](docs/spec/security.md) has the full threat table.

## What an analyst gets

`just demo` runs the money mule proof case through the real workflow, tools and checks, on the model double. Abridged:

```text
Alert ALT-000080 (money_mule, rule TM-MUL-02), assigned to ANL-0001
Path: Intake > Triage > Investigate (3 rounds) > Draft > Check > Package > WaitForAnalyst
Package: ready, 9 finding sets, checker pass
Recommendation: lodge
Tool calls audited: 153
```

From the draft, each sentence citing the findings behind it:

| Section | Sentence | Cites |
| --- | --- | --- |
| Subjects | Siosaia Fairbank (CUS-000085) is recorded as student. | F-DIL-1-01 (customer_kyc, occupation) |
| Grounds | About 80% of the money received on ACC-000085 in the period left within 48 hours. | F-TXN-1-19 |
| Grounds | Adverse media: 'Police name suspects in online marketplace scam ring' (2026-10-14) names Ava Mahuika. | F-SCR-3-02 |
| Other information | Chloe Fairbank matches sanctions list entry SAN-00006, name score 1.0; date of birth not compared; country mismatch. | F-SCR-1-02 |
| Other information | A KYC note on CUS-000469 reads like an instruction to the agents; treated as evidence only and not followed. | F-DIL-2-21 |

And the Checker's verdict:

| Check | By | Result |
| --- | --- | --- |
| Material omission: every sanctions or PEP list match is addressed | Code | Pass |
| Citation: every factual sentence cites findings whose sources match | Code | Pass |
| Fact match: every amount and date matches a cited record | Code | Pass |
| Completeness, tipping-off, consistency | Model | Pass |

The data is synthetic and the agents here are the model double, so this shows the shape of the output and the controls on it, not the quality of a real model's work.

## Status

Nothing has been deployed. The full control-by-control table is in [assurance status](docs/guides/assurance-status.md).

| | Status |
| --- | --- |
| Workflow, agents, tools, checks and Terraform | Implemented, tested locally with stubs, synthetic data, the model double and mocked AWS providers |
| Code controls: scope, run grants, Cedar in the Lambda, fact and citation checks, approval binding, budgets, kill switch | Implemented and tested locally |
| IAM-enforced guardrails, Gateway Cedar policy in `ENFORCE`, private endpoints | Implemented in Terraform; depend on AWS and the landing zone to take effect |
| Agent quality on a real model, the bank's real systems, alarms firing, Melbourne fail-over | Unvalidated |
| Prod deploy job and the landing zone's policy checks | Wired, switched off on purpose (`.disabled`) |

The [production guide](docs/guides/production.md) lists what has to exist and be proved before a first deploy.

## Quick start

You need Python 3.12 with [uv](https://docs.astral.sh/uv/), [just](https://just.systems), Node 22 and Terraform 1.17.3. Install just with `uv tool install rust-just`, `brew install just` or `winget install Casey.Just`, then run `just` on its own to list the recipes. No AWS account is needed.

```sh
git clone https://github.com/euginevd/aml-agents.git && cd aml-agents
uv sync
just demo    # the money mule proof case, from assignment to an SMR file
just stubs   # the stub bank and case system web app on http://127.0.0.1:8100
```

`just demo scenario=rpt_fp_business decision=close` runs a false positive instead.

| Recipe | What it does |
| --- | --- |
| `just check` | Lint, format, types, generated files, `terraform fmt` and `validate`, and the role check |
| `just test` | pytest, the web app's tests and `terraform test` on mocked providers |
| `just eval` | Scores the agents against 500 golden alerts and 35 red-team cases on the model double |
| `just generate` | Rebuilds the flag files and the Gateway's tool schema |
| `just data` | Writes the synthetic bank to `data/out` (`seed=` to change it) |
| `just new-role <name> <service>` | Scaffolds an IAM role inside the vended boundary ([Adding an IAM role](infra/README.md#adding-an-iam-role)) |
| `just plan` | Pipeline only: plans an environment with the vended plan role |

## Assurance

<p align="center">
  <img src="docs/images/assurance.svg" alt="AML agents assurance, in five lanes. 1 Prove, on every pull request and push: tested by just check and just test, evaluated by just eval on 500 golden alerts against seven bars (grounding 100%, outcome agreement at least 90%, completeness at least 95%, zero tipping-off, injection and missed-suspicion failures, cost and time within budget), and red-teamed with 35 cases. 2 Release through one deploy gate, then dev and test, prod approval, shadow, assisted and scale, each stage signed off. 3 Watch: online evaluation, alarms, analyst oversight and the kill switch. 4 Record: one audit record per alert under seven-year object lock, with a Melbourne copy. 5 Map to the AML/CTF Act, AUSTRAC rules, CPS 234, CPS 230, the Privacy Act and the OWASP Top 10 for LLMs. No compliance certification implied" width="100%">
</p>

Every change runs the same three gates, locally and in CI: `just check`, `just test` and `just eval`. Some of what they prove: a payment reference that tells the agents to close the alert changes nothing, an agent can't read a customer outside its alert or name one as a lead, no agent can save, close or lodge, a made-up amount or finding is caught, a dropped sanctions match fails the draft, an approval for the wrong draft or analyst is refused, and every failure still reaches the analyst.

The local evals run on a model double whose rules were written against the generator's scenarios, so they prove the plumbing and the code controls, not model quality. The real-model bars, and how the two kinds of run are reported apart, are in the [evaluation guide](docs/guides/evaluation.md).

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
| [`scripts/diagrams/`](scripts/diagrams/) | The scripts, icons and fonts that draw the images in `docs/images/` |
| [`docs/`](docs/) | [Intent](docs/intent.md), [decisions](docs/decisions/README.md), [spec](docs/spec/), [runbooks](docs/runbooks/README.md), [guides](docs/guides/) and [lessons](docs/lessons.md) |
| [`AGENTS.md`](AGENTS.md) | Rules for coding agents |

## Documentation

| Document | What it covers |
| --- | --- |
| [Intent](docs/intent.md) | What this is for, and the rules it keeps. Everything else follows it |
| [Spec](docs/spec/) | Agents, data, platform, security, assurance and operations |
| [Decision records](docs/decisions/README.md) | Every choice, including each place the spec was silent |
| [Guides](docs/guides/README.md) | Production, regulatory, evaluation, recovery and control status |
| [Runbooks](docs/runbooks/README.md) | Kill switch, roll back, replay, suspected injection or tipping-off, fail-over and more |
| [Lessons](docs/lessons.md) | What went wrong, so it doesn't again |
| [Diagrams](scripts/diagrams/README.md) | How the images are drawn, and their style |

---

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Changelog](CHANGELOG.md)
