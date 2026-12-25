# Decisions

Architecture decision records (ADRs): one short file per decision, in the compact [MADR](https://adr.github.io/madr/) style, as in [landing-zones](https://github.com/euginevd/landing-zones/blob/main/docs/decisions/README.md). Each one covers a topic. The older records they were merged from are in the [archive](#archive), so a number anywhere in the repo still leads to its record.

How they work:

- A record is Context, Risks, Decision, Rationale, Alternatives where there were real ones, Implications and Review. Older records leave out a heading they never had an answer for. Its status is under its title: Proposed, Accepted, Superseded or Withdrawn.
- Records change only by pull request. A reversed decision gets a new record that supersedes the old one; the old one is marked Superseded and moves to `archive/`, so the history is kept.
- Wording fixes and new links are fine in place. A change of substance needs a new record.
- Start a new record from [template.md](template.md), take the next number, and add a row below. The format is the same in every repo, and [reef-architecture](https://github.com/euginevd/reef-architecture/blob/main/decisions/README.md#records-in-other-repos) explains it.

| Record | Decision |
| --- | --- |
| [0102](0102-build-the-agent-layer.md) | Build the agent layer in-house (draft, not signed) |
| [0105](0105-agents.md) | Agents: six agents inside one fixed workflow, each kept apart |
| [0106](0106-human-decision.md) | Human decision: the analyst decides, and very fast approvals get checked |
| [0107](0107-workflow.md) | Workflow: one Step Functions run per alert, and every failure ends with an analyst |
| [0108](0108-models.md) | Models: Claude in Australia, sized to each agent's job |
| [0109](0109-prompts-and-knowledge.md) | Prompts and knowledge: prompts live in Git, and nothing carries between cases |
| [0110](0110-tools.md) | Tools: scoped to one alert, and checked outside the model |
| [0111](0111-landing-zone.md) | Landing zone: the platform vends the base, and this repo builds the app |
| [0112](0112-safeguards.md) | Safeguards: controls that fail closed, in code and access rules |
| [0113](0113-evaluation.md) | Evaluation: a golden set gates every release, and live samples catch drift |
| [0114](0114-releases.md) | Releases: signed for one exact setup, with the evidence kept |
| [0115](0115-pipeline.md) | Pipeline: one workflow deploys dev, then test, and prod is off |
| [0116](0116-infrastructure.md) | Infrastructure: one Terraform root, with a settings file for each environment |
| [0117](0117-flags.md) | Flags: some set what gets built, and some change it in minutes |
| [0118](0118-test-systems.md) | Test systems: made-up data and stand-ins everywhere but prod |
| [0119](0119-records-and-recovery.md) | Records and recovery: seven years of audit, with copies in Melbourne |
| [0120](0120-monitoring-and-cost.md) | Monitoring and cost: set limits that page a person, inside A$10,000 a month |
| [0121](0121-suspicious-matter-reports.md) | Suspicious matter reports: a person lodges, and the deadline is watched |
| [0122](0122-rollout.md) | Rollout: a retail pilot first, on four kinds of alert |
| [0123](0123-docs.md) | Docs: laid out like the spec, and drawn by script |

## AgentCore building blocks

Where each of the ten AgentCore blocks stands, and the record that decides it.

| Block | Used | How | Records |
| --- | --- | --- | --- |
| Runtime | Yes | One runtime per agent, its own container, role and subnets | [0105](0105-agents.md), [0116](0116-infrastructure.md) |
| Memory | No | The landing zone vends it, but no agent uses it and the agent roles can't reach it: each step gets its context from the workflow, so nothing carries across cases | [0109](0109-prompts-and-knowledge.md), [0112](0112-safeguards.md) |
| Gateway | Yes | Every agent tool behind one Lambda target on the vended gateway | [0110](0110-tools.md) |
| Identity | Workload identities only | A workload identity and role per agent, built here inside the vended boundary; scope and the analyst ride in the run grant, so no token vault | [0111](0111-landing-zone.md), [0110](0110-tools.md) |
| Code Interpreter | No | Fixed, tested calculation tools instead | [0110](0110-tools.md) |
| Browser | No | Adverse media from a vetted screening API instead | [0110](0110-tools.md) |
| Observability | Yes | Strands spans through OpenTelemetry, plus the run metrics and alarms | [0120](0120-monitoring-and-cost.md) |
| Policy | Yes, two layers | AgentCore Policy at the Gateway once the landing zone vends the engine (required, in `ENFORCE` mode, for prod), and the Cedar check in the tools Lambda | [0110](0110-tools.md), [0112](0112-safeguards.md) |
| Evaluations | Yes, online | Samples of live traces scored after deploy, beside the deploy gate | [0113](0113-evaluation.md) |
| Harness | No | Our own Strands harness, which enforces the limits and runs locally | [0105](0105-agents.md) |

## Archive

These aren't in force any more. Each one keeps its number and says what replaced it, or why it was dropped.

| Record | Decision | Replaced by |
| --- | --- | --- |
| [0001](archive/0001-workflow-pattern.md) | Workflow pattern | [0105](0105-agents.md) |
| [0002](archive/0002-six-agents.md) | Six agents | [0105](0105-agents.md) |
| [0003](archive/0003-maker-checker.md) | Maker-checker | [0105](0105-agents.md) |
| [0004](archive/0004-human-decision.md) | Human decision | [0106](0106-human-decision.md) |
| [0005](archive/0005-agent-isolation.md) | Agent isolation | [0105](0105-agents.md) |
| [0006](archive/0006-repo-split.md) | Repo split | [0111](0111-landing-zone.md) |
| [0007](archive/0007-security-spine.md) | Security spine | [0112](0112-safeguards.md) |
| [0008](archive/0008-agent-anatomy.md) | Agent anatomy | [0105](0105-agents.md) |
| [0009](archive/0009-prompts-in-git.md) | Prompts in Git | [0109](0109-prompts-and-knowledge.md) |
| [0010](archive/0010-releases.md) | Releases | [0114](0114-releases.md) |
| [0011](archive/0011-code.md) | Code | [0105](0105-agents.md) |
| [0012](archive/0012-step-functions.md) | Step Functions workflow | [0107](0107-workflow.md) |
| [0013](archive/0013-models.md) | Model tiering | [0108](0108-models.md) |
| [0014](archive/0014-endpoint.md) | Endpoint | [0108](0108-models.md) |
| [0015](archive/0015-knowledge.md) | Knowledge | [0109](0109-prompts-and-knowledge.md) |
| [0016](archive/0016-memory.md) | Memory | [0109](0109-prompts-and-knowledge.md) |
| [0017](archive/0017-data.md) | Data | [0118](0118-test-systems.md) |
| [0018](archive/0018-evaluation.md) | Evaluation | [0113](0113-evaluation.md) |
| [0019](archive/0019-go-live-bar.md) | Go-live bar | [0113](0113-evaluation.md) |
| [0020](archive/0020-analyst-interface.md) | Analyst interface | [0106](0106-human-decision.md) |
| [0021](archive/0021-resilience.md) | Resilience | [0119](0119-records-and-recovery.md) |
| [0022](archive/0022-cost.md) | Cost | [0120](0120-monitoring-and-cost.md) |
| [0023](archive/0023-packaging.md) | Packaging | [0115](0115-pipeline.md) |
| [0024](archive/0024-stack.md) | Stack | [0116](0116-infrastructure.md) |
| [0025](archive/0025-intake.md) | Intake | [0107](0107-workflow.md) |
| [0026](archive/0026-inference.md) | Inference | [0108](0108-models.md) |
| [0027](archive/0027-retention.md) | Retention | [0119](0119-records-and-recovery.md) |
| [0028](archive/0028-how-its-built.md) | How it's built | Nothing: it was about how the first version was built, and it is built |
| [0029](archive/0029-alert-types.md) | Alert types | [0122](0122-rollout.md) |
| [0030](archive/0030-rungs.md) | Rungs | [0105](0105-agents.md) |
| [0031](archive/0031-deploy-flags.md) | Deploy flags | [0117](0117-flags.md) |
| [0032](archive/0032-sandbox.md) | Sandbox | [0117](0117-flags.md) |
| [0033](archive/0033-standalone.md) | Standalone | [0117](0117-flags.md) |
| [0034](archive/0034-sandbox-guard.md) | Sandbox guard | [0117](0117-flags.md) |
| [0035](archive/0035-runtime-flags.md) | Runtime flags | [0117](0117-flags.md) |
| [0036](archive/0036-flag-changes.md) | Flag changes | [0117](0117-flags.md) |
| [0037](archive/0037-austrac-submission-api.md) | AUSTRAC submission API | [0121](0121-suspicious-matter-reports.md) |
| [0038](archive/0038-build-order.md) | Build order and local exit tests | Nothing: the build order is finished |
| [0039](archive/0039-local-model-double.md) | Local model double | [0118](0118-test-systems.md) |
| [0040](archive/0040-vended-inputs.md) | Vended inputs | [0111](0111-landing-zone.md) |
| [0041](archive/0041-vended-network.md) | Vended network | [0111](0111-landing-zone.md) |
| [0042](archive/0042-melbourne-copies.md) | Melbourne copies | [0119](0119-records-and-recovery.md) |
| [0043](archive/0043-deploy-matrix.md) | Deploy matrix | [0115](0115-pipeline.md) |
| [0044](archive/0044-flag-names.md) | Flag names and alert-type flags | [0117](0117-flags.md) |
| [0045](archive/0045-contract-details.md) | Contract details | [0107](0107-workflow.md) |
| [0046](archive/0046-golden-set-mix.md) | Golden set mix | [0113](0113-evaluation.md) |
| [0047](archive/0047-stubs-package.md) | Stubs package and case system extras | [0118](0118-test-systems.md) |
| [0048](archive/0048-scope-rule.md) | Scope rule for leads | [0110](0110-tools.md) |
| [0049](archive/0049-run-grants.md) | Run grants for the Gateway Lambda | [0110](0110-tools.md) |
| [0050](archive/0050-guardrails-profiles.md) | Guardrails profiles | [0112](0112-safeguards.md) |
| [0051](archive/0051-tool-shapes.md) | Tool shapes and results | [0110](0110-tools.md) |
| [0052](archive/0052-model-profiles.md) | Models and inference profiles | [0092](archive/0092-tenant-model-profiles.md) |
| [0053](archive/0053-agent-harness.md) | Agent harness | [0105](0105-agents.md) |
| [0054](archive/0054-match-strength.md) | Screening match strength | [0110](0110-tools.md) |
| [0055](archive/0055-workflow-shape.md) | Workflow shape | [0107](0107-workflow.md) |
| [0056](archive/0056-agent-runtime.md) | Agents on AgentCore Runtime | [0105](0105-agents.md) |
| [0057](archive/0057-eval-runner.md) | Eval runner and bars | [0113](0113-evaluation.md) |
| [0058](archive/0058-red-team-library.md) | Red-team library | [0113](0113-evaluation.md) |
| [0059](archive/0059-infra-layout.md) | Terraform layout and settings | [0116](0116-infrastructure.md) |
| [0060](archive/0060-vended-ids.md) | Looking up the gateway and memory | [0111](0111-landing-zone.md) |
| [0061](archive/0061-audit-buckets.md) | Audit and artefact buckets | [0119](0119-records-and-recovery.md) |
| [0062](archive/0062-gateway-target.md) | Tools on the vended Gateway | [0110](0110-tools.md) |
| [0063](archive/0063-stubs-in-aws.md) | Stubs in dev and test | [0118](0118-test-systems.md) |
| [0064](archive/0064-runtime-wiring.md) | Runtime wiring | [0116](0116-infrastructure.md) |
| [0065](archive/0065-monitoring.md) | Monitoring and alarms | [0120](0120-monitoring-and-cost.md) |
| [0066](archive/0066-kill-switch.md) | Kill switch | [0117](0117-flags.md) |
| [0067](archive/0067-pipeline.md) | Pipeline and images | [0115](0115-pipeline.md) |
| [0068](archive/0068-flags-appconfigdata.md) | Flags through the AppConfigData API | [0117](0117-flags.md) |
| [0069](archive/0069-policy-checks-off.md) | Policy checks shipped switched off | [0115](0115-pipeline.md) |
| [0070](archive/0070-hand-over.md) | Hand-over and the local demo | Nothing: the hand-over is finished |
| [0071](archive/0071-app-code-and-tags.md) | App code amla and six mandatory tags | [0111](0111-landing-zone.md) |
| [0072](archive/0072-readme-and-diagrams.md) | README and diagrams on the landing zone's current layout | [0123](0123-docs.md) |
| [0073](archive/0073-gateway-policy.md) | Cedar at the Gateway through AgentCore Policy | [0110](0110-tools.md) |
| [0074](archive/0074-online-evaluation.md) | Online evaluation with AgentCore Evaluations | [0113](0113-evaluation.md) |
| [0075](archive/0075-observability.md) | AgentCore Observability through OpenTelemetry | [0120](0120-monitoring-and-cost.md) |
| [0076](archive/0076-identity.md) | AgentCore Identity: workload identities, no token vault | [0111](0111-landing-zone.md) |
| [0077](archive/0077-no-code-interpreter.md) | No AgentCore Code Interpreter | [0110](0110-tools.md) |
| [0078](archive/0078-no-browser.md) | No AgentCore Browser | [0110](0110-tools.md) |
| [0079](archive/0079-no-agentcore-harness.md) | No AgentCore Harness | [0105](0105-agents.md) |
| [0080](archive/0080-app-roles.md) | Agent roles and workload identities built here, inside the vended boundary | [0111](0111-landing-zone.md) |
| [0081](archive/0081-final-remediation.md) | Final remediation pass: fail closed, bind decisions, budget the alert | [0112](0112-safeguards.md) |
| [0082](archive/0082-replay-timeouts-and-token-count.md) | Failed runs are redriven, agent calls wait for the step, and failed answers count | [0107](0107-workflow.md) |
| [0083](archive/0083-diagrams-by-script.md) | Diagrams drawn by script, in the landing zone's image style | [0123](0123-docs.md) |
| [0084](archive/0084-smr-escalation-by-urgency.md) | SMR deadline escalation follows reporting urgency | [0121](0121-suspicious-matter-reports.md) |
| [0085](archive/0085-intake-edge-cases.md) | A retried intake returns the same run, claims lapse on time, and late alerts get a day | [0107](0107-workflow.md) |
| [0086](archive/0086-smr-deadlines-and-business-days.md) | SMR deadlines: a terrorism financing flag and a business-day calendar with public holidays | [0121](0121-suspicious-matter-reports.md) |
| [0087](archive/0087-setup-hash.md) | Setup hash: one fingerprint per release version | [0114](0114-releases.md) |
| [0088](archive/0088-release-records.md) | Release records: a signed go-live decision per version | [0114](0114-releases.md) |
| [0089](archive/0089-criteria-first-three-tries.md) | Criteria first, three tries | [0114](0114-releases.md) |
| [0090](archive/0090-drill-records.md) | Drill records | [0114](0114-releases.md) |
| [0091](archive/0091-evidence-pack.md) | Evidence pack per release | [0114](0114-releases.md) |
| [0092](archive/0092-tenant-model-profiles.md) | Tenants own their model profiles | [0108](0108-models.md) |
| [0093](archive/0093-judge-model-per-agent.md) | Judge model per agent | [0113](0113-evaluation.md) |
| [0094](archive/0094-business-lines-and-haiku-closures-flags.md) | Business-line and Haiku-closure flags | [0117](0117-flags.md) |
| [0095](archive/0095-retail-pilot-with-haiku-closures.md) | Retail pilot with Haiku closures | [0122](0122-rollout.md) |
| [0096](archive/0096-fairness-bar.md) | Fairness bar | [0113](0113-evaluation.md) |
| [0097](archive/0097-docs-follow-the-tabs.md) | Docs layout follows the spec's tabs | [0123](0123-docs.md) |
| [0098](archive/0098-tripwires.md) | Tripwires | [0120](0120-monitoring-and-cost.md) |
| [0099](archive/0099-code-owners.md) | Code owners by team in a real rollout | [0115](0115-pipeline.md) |
| [0100](archive/0100-fast-approvals.md) | Fast approvals go to a supervisor | [0106](0106-human-decision.md) |
| [0101](archive/0101-payee-names.md) | Payee names that read like instructions are withheld | [0112](0112-safeguards.md) |
| [0103](archive/0103-mid-size-bank.md) | A mid-size bank inside the group | [0122](0122-rollout.md) |
| [0104](archive/0104-prod-budget.md) | Prod's budget is in Australian dollars | [0120](0120-monitoring-and-cost.md) |
