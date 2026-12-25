# 0105. Agents

**Status:** Accepted, 25 December 2026

Replaces [0001](archive/0001-workflow-pattern.md), [0002](archive/0002-six-agents.md), [0003](archive/0003-maker-checker.md), [0005](archive/0005-agent-isolation.md), [0008](archive/0008-agent-anatomy.md), [0011](archive/0011-code.md), [0030](archive/0030-rungs.md), [0053](archive/0053-agent-harness.md), [0056](archive/0056-agent-runtime.md) and [0079](archive/0079-no-agentcore-harness.md).

## Context

Anti-money laundering (AML) alert handling is regulated work that model risk and auditors must be able to replay. Analysts already split it into triage, customer due diligence, transaction analysis, screening, drafting and checking.

## Risks

One agent fooled by planted text steers the others, or a wrong draft reaches an analyst looking right.

## Decision

A fixed workflow runs six agents: Triage, Diligence, Transactions, Screening, Drafter and Checker.

- **Kept apart:** each has its own identity, tools and prompt. Only the workflow passes work between them.
- **Least agency:** code does anything with a fixed answer. Only Diligence, Transactions and Screening get tools. Triage, Drafter and Checker are single model calls.
- **Checked:** Checker reviews every draft before an analyst sees it. A fail goes back to Drafter at most twice, then on to the analyst marked as failed.
- **In the repo:** each agent's prompt, config, tools and code live here.
- **How they run:** Python and the Strands Agents SDK, each agent on its own AgentCore Runtime.
- **One harness:** all six share `aml_runtime`. It enforces the limits, checks the output, and sets IDs, versions and status in code.

## Rationale

- The path is the same every time, so it can be audited and replayed.
- Each agent maps to a step an analyst does today.
- Each step up in agency adds cost and risk, so it has to be earned.
- A shared harness means a limit can't drift between agents.

## Alternatives

- **One agent that picks its own next step:** hard to test, and harder to explain.
- **AgentCore Harness:** a configuration can't enforce our limits, add the run grant outside the model or run locally.

## Implications

- Adding a step means changing the workflow, reviewed like any code.
- A new agent needs its own identity, tool list and guardrail.
- We maintain the harness ourselves.

## Review

Look at this again if AgentCore Harness can enforce these controls itself and run locally.

The agents are in [Application](../spec/application.md).
