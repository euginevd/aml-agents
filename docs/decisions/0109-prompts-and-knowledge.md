# 0109. Prompts and knowledge

**Status:** Accepted, 25 December 2026

Replaces [0009](archive/0009-prompts-in-git.md), [0015](archive/0015-knowledge.md) and [0016](archive/0016-memory.md).

## Context

Bedrock Prompt Management's console allows edits that skip review. A store of customer records, or long-term memory, would copy restricted data and could mix one case with another.

## Risks

A prompt changes with nobody reviewing it, or one customer's details turn up in another's case.

## Decision

- **Prompts:** Git is the master copy. The pipeline publishes them to Bedrock Prompt Management, and nobody edits in the console.
- **Knowledge:** Bedrock Knowledge Bases hold policy and typology guides only.
- **Memory:** agents have none. Each step gets its context from the workflow, and the agent roles can't reach AgentCore Memory.

## Rationale

- Change control and approvals already live in Git.
- Evidence comes from systems of record through tools, never from a vector store.
- With no memory, nothing can leak between cases.

## Alternatives

- **Short-term memory for one case:** this was the first choice, but no agent used it and nothing enforced the limit.

## Implications

- A prompt change is a pull request, with passing evals and the model owner's review.
- Nothing writes to the knowledge base while agents run.

## Review

Look at this again if an agent needs context that the workflow can't pass to it.

The data rules are in [Data](../spec/data.md).
