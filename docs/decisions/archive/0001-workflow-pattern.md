# 0001. Workflow pattern

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

AML alert handling is regulated work that model risk and auditors must be able to replay. A free-roaming agent that picks its own next step is hard to test and harder to explain.

## Decision

A fixed workflow is the orchestrator, with specialist agents inside each step.

## Rationale

Auditable and repeatable, the way banks run regulated work. Code does anything with a fixed answer, the model only judgement and writing, and the analyst decides.

## Implications

Every alert takes the same path through Step Functions. Agents can use judgement only inside their own step. Adding a step means changing the workflow definition, which is reviewed like any code.
