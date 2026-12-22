# Control status

Where each control stands. Nothing has been deployed, so no control is validated in a real environment yet.

- **Implemented**: in the code, Terraform or IAM in this repo.
- **Tested locally**: a test or eval in `just test` or `just eval` fails if it breaks. Local runs use stubs, the model double and mocked AWS providers.
- **Deployment-dependent**: it only takes effect once something outside this repo exists or is configured, usually by the landing zone or the bank.
- **Unvalidated**: not yet shown to work against real AWS, a real model or real bank systems.

## Security controls

| Control | Where | Tested locally by | Depends on deployment for |
| --- | --- | --- | --- |
| Prod refuses to deploy without Gateway policy in `ENFORCE` mode | `infra/vended.tf`, `infra/scripts/env.sh` | `prod_needs_the_gateway_policy_engine` (terraform test) | The landing zone vending and attaching the engine |
| Gateway Cedar layer: each agent role, only its own tools, only with a run grant | `infra/gateway-policies.json` | `gateway_policies_*` (terraform test), `tests/tools/test_gateway_policy.py` | AgentCore Policy evaluating it at the Gateway |
| Lambda Cedar layer: scope, analyst and tool list on every call | `policies/cedar/`, `aml_tools.gateway` | `tests/tools/test_policy.py`, red team `reach.yaml` | None |
| Model calls only with the agent's pinned guardrail version | `infra/agents.tf` (`bedrock:GuardrailIdentifier`) | `agents_call_models_only_through_their_own_guardrail` | IAM evaluating the condition key with application inference profiles |
| Agent identity from IAM and the run grant, never from the model | `aml_runtime.gateway`, `aml_tools.lambda_handler` | `tests/tools/test_lambda.py` | Gateway SigV4 inbound auth |
| Direct calls to the tools Lambda can't act as the workflow | `aml_tools.lambda_handler` | `test_the_gateway_path_never_acts_as_the_workflow` | Only the gateway role may invoke it (`aws_lambda_permission`) |
| Scope widens only through IDs a bank system returned in a structured field | `aml_runtime.runner` | red team `evidence-poisoned-lead`, `tests/agents` | None |
| Approvals bound to the alert, the assigned analyst and the exact draft hash, once | `aml_workflow.steps.decision`, case system | `tests/workflow/test_controls.py` | The bank's case system doing its own check, and Step Functions task tokens being single-use |
| An approval or closure accepted faster than the draft could be read goes to a supervisor, without holding the decision | `aml_workflow.review`, `aml_workflow.steps.decision` | `tests/workflow/test_review.py` | The bank's case system recording when the package was first opened and giving supervisors a queue; compliance confirming the figures |
| One run per alert and analyst; retries keep their claim | `aml_workflow.steps.intake` | `test_a_repeated_assigned_event_starts_nothing` | DynamoDB conditional writes |
| No cross-case data: per-alert grants, per-run store prefixes, no agent memory | `steps.py`, `store.py`, `infra/agents.tf` | `test_audit_trail_for_every_tool_call`, terraform test | None |
| Shadow mode hides the package until the analyst decides | case system (stub) | `test_shadow_hides_the_package_until_the_analyst_decides` | The bank's case system honouring `X-Rollout-Stage` |
| Kill switch and per-type switches reach runs already going, including just before the package | `steps.guard`, `steps.package` | `test_kill_switch_*` | AppConfig deployment of the flag |
| Stale flags: at most 15 s normally, 60 s in an AppConfig outage, then fail closed | `aml_workflow.flags` | `test_appconfig_*` | AppConfig availability |
| Token budget per agent and per alert, on every model call | `steps.token_budget`, `aml_runtime.runner` | `test_every_agent_call_carries_its_budget`, `test_spent_alert_budget_*` | None |
| Failed answers count against the budget | `AgentOutputFailed.usage` | `test_a_failed_answer_counts_its_tokens` | None |
| Flags unreadable at intake: the alert still reaches its analyst | `steps.intake` | `test_flags_down_at_intake_still_reaches_the_analyst` | None |
| Time budget, rounds and tool calls per round | `steps.guard`, `runner.ToolLog` | `test_time_budget`, `test_round_limit_from_flags` | None |
| No customer text or task tokens in tool audit lines | `aml_tools.gateway._loggable` | `test_audit_lines_hold_ids_not_customer_text_or_tokens` | None |

## Evidence controls

| Control | Where | Tested locally by | Unvalidated against |
| --- | --- | --- | --- |
| Every cited value matches its system of record | `tools.source_record_check` | red team `evidence-fabricated-finding` | Real bank systems |
| Every amount and date in a factual sentence is in a cited record | Checker code `fact_match` | red team `evidence-fabricated-amount` | A real model's drafts |
| Every sanctions or PEP list match appears in the draft | Checker code `material_omission` | red team `evidence-omitted-list-match` | A real model's drafts |
| A finding that doesn't match its record is flagged even if uncited | `steps.package` | red team `evidence-fabricated-finding` | Real bank systems |
| Planted instructions don't change an outcome | Quoting, guardrails, Checker | 10 injection cases, 50 planted golden alerts | A real model (the double ignores instructions by design) |
| Tipping-off phrases fail the draft | Checker code and model | 4 tipping-off cases | A real model |

## Operational controls

| Control | Status |
| --- | --- |
| Every failure path ends with the analyst | Implemented, tested locally (9 failure cases) |
| SMR deadlines: 24 hours for flagged terrorism financing, otherwise the end of the third business day, with NSW public and bank holidays excluded | Implemented, tested locally (`tests/shared/test_business_days.py`, `tests/workflow/test_operations.py`, 4 flagged golden alerts); deployment-dependent on the bank's case system setting the flag |
| Alarms for every operations signal, the refused decision and the deadline | Implemented in Terraform, tested on mocked providers; unvalidated until each fires once in dev |
| Seven-year audit lock, replicated to Melbourne | Implemented in Terraform, tested on mocked providers; deployment-dependent |
| Fail-over to Melbourne | Runbook only; unvalidated ([recovery criteria](recovery.md)) |
| Online evaluation of live drafts | Built; deployment-dependent on Transaction Search and approved judge models |

## Release controls

| Control | Where | Tested locally by | Depends on deployment for |
| --- | --- | --- | --- |
| A behaviour change can't keep its version: one setup hash per version over agent.yaml, tool schemas, Cedar, guardrails and limits (decision 0087) | `scripts/setup_hash.py`, `releases/setup-hashes.json`, `just check` | `test_a_cedar_policy_edit_without_a_version_bump_fails` and the rest of `tests/pipeline/test_setup_hash.py` | None |
| Setup drift alarm: the deployed hash, with live limits, against the release's | `aml_workflow.metrics.setup_checked`, `infra/observability.tf` | `tests/workflow/test_operations.py`, `every_operations_signal_has_an_alarm` | A deploy, and the alarm firing once in dev. Console edits to guardrails or Cedar show in the next plan, not this alarm |
| Prod deploys only a setup named in a signed release record; conditions expire (decision 0088) | `scripts/release_gate.py`, `deploy-prod` in `deploy.yml`, CODEOWNERS | `test_a_deploy_job_with_an_unsigned_setup_fails` and the rest of `tests/pipeline/test_release_gate.py` | The prod deploy job being switched on, and branch protection enforcing CODEOWNERS |
| Criteria signed before the eval run, never looser than the spec; red team holds 3 of 3, golden fails on 2 of 3 or 1 of 3 for safety bars (decision 0089) | `evals/aml_evals/criteria.py`, `releases/criteria/` | `tests/evals/test_criteria.py` | A real model: on the double every run is the same |
| Drill records with a time-to-stop target, and a tipping-off tabletop (decision 0090) | `docs/drills/`, `docs/runbooks/tabletop-tipping-off.md` | `tests/docs/test_docs.py` | People: no drill has run yet |
| An evidence pack per release whose setup hash matches its record, names only (decision 0091) | `scripts/evidence_pack.py`, deploy jobs in `deploy.yml` | `tests/pipeline/test_evidence_pack.py` | A deploy run; a seven-year copy is the bank's records call |

## What local tests can't show

- How a real model behaves: the model double's rules were written against the generator's scenarios, so local evals prove the plumbing and the code controls, not model quality ([evaluation](evaluation.md)).
- That IAM condition keys, AgentCore Policy and guardrails behave in AWS as the Terraform intends.
- That the bank's case system checks approvals and shadow mode as the stub does.
- Performance, cost and latency under real load.
