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
