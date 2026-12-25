# 0008. Agent anatomy

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

An agent's behaviour comes from its prompt, its settings, its tools and its code. If any lives outside Git, a review misses it.

## Decision

Prompt, config, tools and code per agent, all in the repo.

## Rationale

One place to review, test and audit.

## Implications

Each agent is a folder under app/agents/<name>/ with prompt.md, agent.yaml and src/. Tools live in app/tools/ and policies in policies/.
