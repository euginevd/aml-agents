# Decisions

One record per decision, from the spec's Decisions tab. Records from 0037 on were made during the build where the spec was silent or contradicted itself.

Each has five headings: Context, Decision, Why, Consequences and Status.

| # | Decision | Area | Status |
| --- | --- | --- | --- |
| 0001 | [Workflow pattern](0001-workflow-pattern.md) | Agents | Accepted |
| 0002 | [Six agents](0002-six-agents.md) | Agents | Accepted |
| 0003 | [Maker-checker](0003-maker-checker.md) | Agents | Accepted |
| 0004 | [Human decision](0004-human-decision.md) | Agents | Accepted |
| 0005 | [Agent isolation](0005-agent-isolation.md) | Agents | Accepted |
| 0006 | [Repo split](0006-repo-split.md) | Agents | Accepted |
| 0007 | [Security spine](0007-security-spine.md) | Agents | Accepted |
| 0008 | [Agent anatomy](0008-agent-anatomy.md) | Build | Accepted |
| 0009 | [Prompts in Git](0009-prompts-in-git.md) | Build | Accepted |
| 0010 | [Releases](0010-releases.md) | Build | Accepted |
| 0011 | [Code](0011-code.md) | Build | Accepted |
| 0012 | [Step Functions workflow](0012-step-functions.md) | Build | Accepted |
| 0013 | [Model tiering](0013-models.md) | Build | Accepted |
| 0014 | [Endpoint](0014-endpoint.md) | Build | Accepted |
| 0015 | [Knowledge](0015-knowledge.md) | Build | Accepted |
| 0016 | [Memory](0016-memory.md) | Build | Accepted |
| 0017 | [Data](0017-data.md) | Delivery | Accepted |
| 0018 | [Evaluation](0018-evaluation.md) | Delivery | Accepted |
| 0019 | [Go-live bar](0019-go-live-bar.md) | Delivery | Accepted |
| 0020 | [Analyst interface](0020-analyst-interface.md) | Delivery | Accepted |
| 0021 | [Resilience](0021-resilience.md) | Delivery | Accepted |
| 0022 | [Cost](0022-cost.md) | Delivery | Accepted |
| 0023 | [Packaging](0023-packaging.md) | Delivery | Accepted |
| 0024 | [Stack](0024-stack.md) | Delivery | Accepted |
| 0025 | [Intake](0025-intake.md) | Delivery | Accepted |
| 0026 | [Inference](0026-inference.md) | Delivery | Accepted |
| 0027 | [Retention](0027-retention.md) | Delivery | Accepted |
| 0028 | [How it's built](0028-how-its-built.md) | Delivery | Accepted |
| 0029 | [Alert types](0029-alert-types.md) | Delivery | Accepted |
| 0030 | [Rungs](0030-rungs.md) | Delivery | Accepted |
| 0031 | [Deploy flags](0031-deploy-flags.md) | Flags | Accepted |
| 0032 | [Sandbox](0032-sandbox.md) | Flags | Accepted |
| 0033 | [Standalone](0033-standalone.md) | Flags | Accepted |
| 0034 | [Sandbox guard](0034-sandbox-guard.md) | Flags | Accepted |
| 0035 | [Runtime flags](0035-runtime-flags.md) | Flags | Accepted |
| 0036 | [Flag changes](0036-flag-changes.md) | Flags | Accepted |
| 0037 | [AUSTRAC submission API](0037-austrac-submission-api.md) | Delivery | Open |
| 0038 | [Build order and local exit tests](0038-build-order.md) | Build | Accepted |
| 0039 | [Local model double](0039-local-model-double.md) | Build | Accepted |
| 0040 | [Vended inputs](0040-vended-inputs.md) | Platform | Accepted |
| 0041 | [Vended network](0041-vended-network.md) | Platform | Accepted |
| 0042 | [Melbourne copies](0042-melbourne-copies.md) | Platform | Accepted |
| 0043 | [Deploy matrix](0043-deploy-matrix.md) | Delivery | Accepted |
| 0044 | [Flag names and alert-type flags](0044-flag-names.md) | Flags | Accepted |
| 0045 | [Contract details](0045-contract-details.md) | Build | Accepted |
| 0046 | [Golden set mix](0046-golden-set-mix.md) | Data | Accepted |
| 0047 | [Stubs package and case system extras](0047-stubs-package.md) | Data | Accepted |
| 0048 | [Scope rule for leads](0048-scope-rule.md) | Tools | Accepted |
| 0049 | [Run grants for the Gateway Lambda](0049-run-grants.md) | Tools | Accepted |
| 0050 | [Guardrails profiles](0050-guardrails-profiles.md) | Security | Accepted |
| 0051 | [Tool shapes and results](0051-tool-shapes.md) | Tools | Accepted |
| 0052 | [Models and inference profiles](0052-model-profiles.md) | Agents | Accepted |
| 0053 | [Agent harness](0053-agent-harness.md) | Agents | Accepted |
| 0054 | [Screening match strength](0054-match-strength.md) | Tools | Accepted |
| 0055 | [Workflow shape](0055-workflow-shape.md) | Workflow | Accepted |
| 0056 | [Agents on AgentCore Runtime](0056-agent-runtime.md) | Workflow | Accepted |
| 0057 | [Eval runner and bars](0057-eval-runner.md) | Assurance | Accepted |
| 0058 | [Red-team library](0058-red-team-library.md) | Assurance | Accepted |
| 0059 | [Terraform layout and settings](0059-infra-layout.md) | Platform | Accepted |
| 0060 | [Looking up the gateway and memory](0060-vended-ids.md) | Platform | Accepted |
| 0061 | [Audit and artefact buckets](0061-audit-buckets.md) | Platform | Accepted |
| 0062 | [Tools on the vended Gateway](0062-gateway-target.md) | Tools | Accepted |
| 0063 | [Stubs in dev and test](0063-stubs-in-aws.md) | Data | Accepted |
| 0064 | [Runtime wiring](0064-runtime-wiring.md) | Platform | Accepted |
| 0065 | [Monitoring and alarms](0065-monitoring.md) | Operations | Accepted |
| 0066 | [Kill switch](0066-kill-switch.md) | Operations | Accepted |
| 0067 | [Pipeline and images](0067-pipeline.md) | Delivery | Accepted |
| 0068 | [Flags through the AppConfigData API](0068-flags-appconfigdata.md) | Platform | Accepted |
| 0069 | [Policy checks shipped switched off](0069-policy-checks-off.md) | Delivery | Accepted |
| 0070 | [Hand-over and the local demo](0070-hand-over.md) | Delivery | Accepted |
| 0071 | [App code amla and six mandatory tags](0071-app-code-and-tags.md) | Platform | Accepted |
| 0072 | [README and diagrams on the landing zone's current layout](0072-readme-and-diagrams.md) | Delivery | Accepted |
| 0073 | [Cedar at the Gateway through AgentCore Policy](0073-gateway-policy.md) | Tools | Accepted |
| 0074 | [Online evaluation with AgentCore Evaluations](0074-online-evaluation.md) | Assurance | Accepted |
| 0075 | [AgentCore Observability through OpenTelemetry](0075-observability.md) | Operations | Accepted |
| 0076 | [AgentCore Identity: workload identities, no token vault](0076-identity.md) | Security | Accepted |
| 0077 | [No AgentCore Code Interpreter](0077-no-code-interpreter.md) | Tools | Accepted |
| 0078 | [No AgentCore Browser](0078-no-browser.md) | Tools | Accepted |
| 0079 | [No AgentCore Harness](0079-no-agentcore-harness.md) | Agents | Accepted |
| 0080 | [Agent roles and workload identities built here, inside the vended boundary](0080-app-roles.md) | Platform | Accepted |
| 0081 | [Final remediation pass: fail closed, bind decisions, budget the alert](0081-final-remediation.md) | Security | Accepted |
| 0082 | [Failed runs are redriven, agent calls wait for the step, and failed answers count](0082-replay-timeouts-and-token-count.md) | Workflow | Accepted |
| 0083 | [Diagrams drawn by script, in the landing zone's image style](0083-diagrams-by-script.md) | Delivery | Accepted |
| 0084 | [SMR deadline escalation follows reporting urgency](0084-smr-escalation-by-urgency.md) | Operations | Accepted |
| 0085 | [A retried intake returns the same run, claims lapse on time, and late alerts get a day](0085-intake-edge-cases.md) | Workflow | Accepted |
| 0086 | [SMR deadlines: a terrorism financing flag and a business-day calendar with public holidays](0086-smr-deadlines-and-business-days.md) | Operations | Accepted |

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
