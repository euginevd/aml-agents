# Decisions

Architecture decision records (ADRs): one short file per decision, in the compact [MADR](https://adr.github.io/madr/) style, as in [landing-zones](https://github.com/euginevd/landing-zones/blob/main/docs/decisions/README.md). Records 0001 to 0036 come from the spec's Decisions tab; from 0037 on they were made during the build where the spec was silent or contradicted itself.

How they work:

- A record is Context, Risks, Decision, Rationale, Alternatives where there were real ones, Implications and Review. Older records leave out a heading they never had an answer for. Its status is under its title: Proposed, Accepted, Superseded or Withdrawn. Area and owner live in the table below.
- Records change only by pull request. A reversed decision gets a new record that supersedes the old one; the old one is marked Superseded and moves to `archive/`, so the history is kept.
- Wording fixes and new links are fine in place. A change of substance needs a new record.
- Start a new record from [template.md](template.md), take the next number, and add a row below. The format is the same in every repo, and [reef-architecture](https://github.com/euginevd/reef-architecture/blob/main/decisions/README.md#records-in-other-repos) explains it.

All records are dated 19 December 2026; a later record gives its date under its title.

| ID | Decision | Status | Area | Owner |
| --- | --- | --- | --- | --- |
| 0001 | [Workflow pattern](0001-workflow-pattern.md) | accepted | Agents | aml-agents team |
| 0002 | [Six agents](0002-six-agents.md) | accepted | Agents | aml-agents team |
| 0003 | [Maker-checker](0003-maker-checker.md) | accepted | Agents | aml-agents team |
| 0004 | [Human decision](0004-human-decision.md) | accepted | Agents | aml-agents team |
| 0005 | [Agent isolation](0005-agent-isolation.md) | accepted | Agents | aml-agents team |
| 0006 | [Repo split](0006-repo-split.md) | accepted | Agents | aml-agents team |
| 0007 | [Security spine](0007-security-spine.md) | accepted | Agents | aml-agents team |
| 0008 | [Agent anatomy](0008-agent-anatomy.md) | accepted | Build | aml-agents team |
| 0009 | [Prompts in Git](0009-prompts-in-git.md) | accepted | Build | aml-agents team |
| 0010 | [Releases](0010-releases.md) | accepted | Build | aml-agents team |
| 0011 | [Code](0011-code.md) | accepted | Build | aml-agents team |
| 0012 | [Step Functions workflow](0012-step-functions.md) | accepted | Build | aml-agents team |
| 0013 | [Model tiering](0013-models.md) | accepted | Build | aml-agents team |
| 0014 | [Endpoint](0014-endpoint.md) | accepted | Build | aml-agents team |
| 0015 | [Knowledge](0015-knowledge.md) | accepted | Build | aml-agents team |
| 0016 | [Memory](0016-memory.md) | accepted, partly superseded | Build | aml-agents team |
| 0017 | [Data](0017-data.md) | accepted | Delivery | aml-agents team |
| 0018 | [Evaluation](0018-evaluation.md) | accepted | Delivery | aml-agents team |
| 0019 | [Go-live bar](0019-go-live-bar.md) | accepted | Delivery | aml-agents team |
| 0020 | [Analyst interface](0020-analyst-interface.md) | accepted | Delivery | aml-agents team |
| 0021 | [Resilience](0021-resilience.md) | accepted | Delivery | aml-agents team |
| 0022 | [Cost](0022-cost.md) | accepted | Delivery | aml-agents team |
| 0023 | [Packaging](0023-packaging.md) | accepted | Delivery | aml-agents team |
| 0024 | [Stack](0024-stack.md) | accepted | Delivery | aml-agents team |
| 0025 | [Intake](0025-intake.md) | accepted | Delivery | aml-agents team |
| 0026 | [Inference](0026-inference.md) | accepted | Delivery | aml-agents team |
| 0027 | [Retention](0027-retention.md) | accepted | Delivery | aml-agents team |
| 0028 | [How it's built](0028-how-its-built.md) | accepted | Delivery | aml-agents team |
| 0029 | [Alert types](0029-alert-types.md) | accepted | Delivery | aml-agents team |
| 0030 | [Rungs](0030-rungs.md) | accepted | Delivery | aml-agents team |
| 0031 | [Deploy flags](0031-deploy-flags.md) | accepted | Flags | aml-agents team |
| 0032 | [Sandbox](0032-sandbox.md) | accepted | Flags | aml-agents team |
| 0033 | [Standalone](0033-standalone.md) | accepted, partly superseded | Flags | aml-agents team |
| 0034 | [Sandbox guard](0034-sandbox-guard.md) | accepted | Flags | aml-agents team |
| 0035 | [Runtime flags](0035-runtime-flags.md) | accepted | Flags | aml-agents team |
| 0036 | [Flag changes](0036-flag-changes.md) | accepted | Flags | aml-agents team |
| 0037 | [AUSTRAC submission API](0037-austrac-submission-api.md) | proposed | Delivery | aml-agents team |
| 0038 | [Build order and local exit tests](0038-build-order.md) | accepted | Build | aml-agents team |
| 0039 | [Local model double](0039-local-model-double.md) | accepted | Build | aml-agents team |
| 0040 | [Vended inputs](0040-vended-inputs.md) | accepted, partly superseded | Platform | aml-agents team |
| 0041 | [Vended network](0041-vended-network.md) | accepted | Platform | aml-agents team |
| 0042 | [Melbourne copies](0042-melbourne-copies.md) | accepted | Platform | aml-agents team |
| 0043 | [Deploy matrix](0043-deploy-matrix.md) | accepted | Delivery | aml-agents team |
| 0044 | [Flag names and alert-type flags](0044-flag-names.md) | accepted | Flags | aml-agents team |
| 0045 | [Contract details](0045-contract-details.md) | accepted | Build | aml-agents team |
| 0046 | [Golden set mix](0046-golden-set-mix.md) | accepted | Data | aml-agents team |
| 0047 | [Stubs package and case system extras](0047-stubs-package.md) | accepted | Data | aml-agents team |
| 0048 | [Scope rule for leads](0048-scope-rule.md) | accepted | Tools | aml-agents team |
| 0049 | [Run grants for the Gateway Lambda](0049-run-grants.md) | accepted | Tools | aml-agents team |
| 0050 | [Guardrails profiles](0050-guardrails-profiles.md) | accepted | Security | security |
| 0051 | [Tool shapes and results](0051-tool-shapes.md) | accepted | Tools | aml-agents team |
| 0052 | [Models and inference profiles](archive/0052-model-profiles.md) | superseded | Agents | aml-agents team |
| 0053 | [Agent harness](0053-agent-harness.md) | accepted | Agents | aml-agents team |
| 0054 | [Screening match strength](0054-match-strength.md) | accepted | Tools | aml-agents team |
| 0055 | [Workflow shape](0055-workflow-shape.md) | accepted | Workflow | aml-agents team |
| 0056 | [Agents on AgentCore Runtime](0056-agent-runtime.md) | accepted | Workflow | aml-agents team |
| 0057 | [Eval runner and bars](0057-eval-runner.md) | accepted | Assurance | model owners |
| 0058 | [Red-team library](0058-red-team-library.md) | accepted | Assurance | model owners |
| 0059 | [Terraform layout and settings](0059-infra-layout.md) | accepted | Platform | aml-agents team |
| 0060 | [Looking up the gateway and memory](0060-vended-ids.md) | accepted, partly superseded | Platform | aml-agents team |
| 0061 | [Audit and artefact buckets](0061-audit-buckets.md) | accepted | Platform | aml-agents team |
| 0062 | [Tools on the vended Gateway](0062-gateway-target.md) | accepted | Tools | aml-agents team |
| 0063 | [Stubs in dev and test](0063-stubs-in-aws.md) | accepted | Data | aml-agents team |
| 0064 | [Runtime wiring](0064-runtime-wiring.md) | accepted | Platform | aml-agents team |
| 0065 | [Monitoring and alarms](0065-monitoring.md) | accepted | Operations | aml-agents team |
| 0066 | [Kill switch](0066-kill-switch.md) | accepted | Operations | aml-agents team |
| 0067 | [Pipeline and images](0067-pipeline.md) | accepted | Delivery | aml-agents team |
| 0068 | [Flags through the AppConfigData API](0068-flags-appconfigdata.md) | accepted | Platform | aml-agents team |
| 0069 | [Policy checks shipped switched off](0069-policy-checks-off.md) | accepted | Delivery | aml-agents team |
| 0070 | [Hand-over and the local demo](0070-hand-over.md) | accepted, partly superseded | Delivery | aml-agents team |
| 0071 | [App code amla and six mandatory tags](0071-app-code-and-tags.md) | accepted, partly superseded | Platform | aml-agents team |
| 0072 | [README and diagrams on the landing zone's current layout](0072-readme-and-diagrams.md) | accepted, partly superseded | Delivery | aml-agents team |
| 0073 | [Cedar at the Gateway through AgentCore Policy](0073-gateway-policy.md) | accepted | Tools | aml-agents team |
| 0074 | [Online evaluation with AgentCore Evaluations](0074-online-evaluation.md) | accepted | Assurance | model owners |
| 0075 | [AgentCore Observability through OpenTelemetry](0075-observability.md) | accepted | Operations | aml-agents team |
| 0076 | [AgentCore Identity: workload identities, no token vault](0076-identity.md) | accepted, partly superseded | Security | security |
| 0077 | [No AgentCore Code Interpreter](0077-no-code-interpreter.md) | accepted | Tools | aml-agents team |
| 0078 | [No AgentCore Browser](0078-no-browser.md) | accepted | Tools | aml-agents team |
| 0079 | [No AgentCore Harness](0079-no-agentcore-harness.md) | accepted | Agents | aml-agents team |
| 0080 | [Agent roles and workload identities built here, inside the vended boundary](0080-app-roles.md) | accepted | Platform | aml-agents team |
| 0081 | [Final remediation pass: fail closed, bind decisions, budget the alert](0081-final-remediation.md) | accepted | Security | security |
| 0082 | [Failed runs are redriven, agent calls wait for the step, and failed answers count](0082-replay-timeouts-and-token-count.md) | accepted | Workflow | aml-agents team |
| 0083 | [Diagrams drawn by script, in the landing zone's image style](0083-diagrams-by-script.md) | accepted | Delivery | aml-agents team |
| 0084 | [SMR deadline escalation follows reporting urgency](0084-smr-escalation-by-urgency.md) | accepted, partly superseded | Operations | aml-agents team |
| 0085 | [A retried intake returns the same run, claims lapse on time, and late alerts get a day](0085-intake-edge-cases.md) | accepted | Workflow | aml-agents team |
| 0086 | [SMR deadlines: a terrorism financing flag and a business-day calendar with public holidays](0086-smr-deadlines-and-business-days.md) | accepted | Operations | aml-agents team |
| 0087 | [Setup hash](0087-setup-hash.md) | accepted | Assurance | aml-agents team |
| 0088 | [Release records](0088-release-records.md) | accepted | Assurance | aml-agents team |
| 0089 | [Criteria first, three tries](0089-criteria-first-three-tries.md) | accepted | Assurance | aml-agents team |
| 0090 | [Drill records](0090-drill-records.md) | accepted | Operations | aml-agents team |
| 0091 | [Evidence pack per release](0091-evidence-pack.md) | accepted | Assurance | aml-agents team |
| 0092 | [Tenants own their model profiles](0092-tenant-model-profiles.md) | accepted | Platform | aml-agents team |
| 0093 | [Judge model per agent](0093-judge-model-per-agent.md) | accepted | Assurance | aml-agents team |
| 0094 | [Business-line and Haiku-closure flags](0094-business-lines-and-haiku-closures-flags.md) | accepted | Operations | aml-agents team |
| 0095 | [Retail pilot with Haiku closures](0095-retail-pilot-with-haiku-closures.md) | accepted | Agents | aml-agents team |
| 0096 | [Fairness bar](0096-fairness-bar.md) | accepted | Assurance | aml-agents team |
| 0097 | [Docs layout follows the spec's tabs](0097-docs-follow-the-tabs.md) | accepted | Delivery | aml-agents team |
| 0098 | [Tripwires](0098-tripwires.md) | accepted | Operations | aml-agents team |
| 0099 | [Code owners by team in a real rollout](0099-code-owners.md) | accepted | Delivery | aml-agents team |
| 0100 | [Fast approvals go to a supervisor](0100-fast-approvals.md) | accepted | Assurance | aml-agents team |
| 0101 | [Payee names that read like instructions are withheld](0101-payee-names.md) | accepted | Security | aml-agents team |
| 0102 | [Build the agent layer in-house](0102-build-the-agent-layer.md) | draft | Delivery | Head of financial crime |
| 0103 | [A mid-size bank inside the group](0103-mid-size-bank.md) | accepted | Context | aml-agents team |
| 0104 | [Prod's budget is in Australian dollars](0104-prod-budget.md) | accepted | Operations | aml-agents team |

## AgentCore building blocks

Where each of the ten AgentCore blocks stands, and the record that decides it.

| Block | Used | How | Records |
| --- | --- | --- | --- |
| Runtime | Yes | One runtime per agent, its own container, role and subnets | [0056](0056-agent-runtime.md), [0064](0064-runtime-wiring.md) |
| Memory | No | The landing zone vends it, but no agent uses it and the agent roles can't reach it: each step gets its context from the workflow, so nothing carries across cases | [0016](0016-memory.md), [0081](0081-final-remediation.md) |
| Gateway | Yes | Every agent tool behind one Lambda target on the vended gateway | [0062](0062-gateway-target.md) |
| Identity | Workload identities only | A workload identity and role per agent, built here inside the vended boundary; scope and the analyst ride in the run grant, so no token vault | [0076](0076-identity.md), [0080](0080-app-roles.md), [0049](0049-run-grants.md) |
| Code Interpreter | No | Fixed, tested calculation tools instead | [0077](0077-no-code-interpreter.md) |
| Browser | No | Adverse media from a vetted screening API instead | [0078](0078-no-browser.md) |
| Observability | Yes | Strands spans through OpenTelemetry, plus the run metrics and alarms | [0075](0075-observability.md), [0065](0065-monitoring.md) |
| Policy | Yes, two layers | AgentCore Policy at the Gateway once the landing zone vends the engine (required, in `ENFORCE` mode, for prod), and the Cedar check in the tools Lambda | [0073](0073-gateway-policy.md), [0081](0081-final-remediation.md) |
| Evaluations | Yes, online | Samples of live traces scored after deploy, beside the deploy gate | [0074](0074-online-evaluation.md), [0057](0057-eval-runner.md) |
| Harness | No | Our own Strands harness, which enforces the limits and runs locally | [0079](0079-no-agentcore-harness.md), [0053](0053-agent-harness.md) |
