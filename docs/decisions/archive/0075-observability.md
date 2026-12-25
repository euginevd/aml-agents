# 0075. AgentCore Observability through OpenTelemetry

**Status:** Superseded by [0120](../0120-monitoring-and-cost.md), 25 December 2026. Accepted 19 December 2026.

## Context

Platform 1 asks for one trace per alert through AgentCore Observability. The runtimes wrote logs and X-Ray segments, but the Strands agents' own spans (each model call and tool call) went nowhere, because nothing exported them. Online evaluation (decision 0074) reads those spans.

## Decision

Each agent image runs under `opentelemetry-instrument` with the AWS distribution of OpenTelemetry (`aws-opentelemetry-distro`, pinned in the lock file). AgentCore Runtime sets the exporter, so the spans land in CloudWatch's `aws/spans` with the runtime's service name and show in the AgentCore Observability dashboards. Run metrics and alarms stay as decision 0065 set them.

## Rationale

It's the route AWS documents for agents on AgentCore Runtime, it needs no code in the harness, and it gives online evaluation and the on-call engineer the same trace of every model and tool call.

## Implications

Spans carry prompts and answers, so they hold customer data in prod. They stay in the account, under CloudWatch's retention for `aws/spans`, which the landing zone sets along with Transaction Search. The local runs and tests don't use the wrapper, so they are unchanged. The images can't be built in this sandbox, so the first dev deploy is where the spans are first seen.
