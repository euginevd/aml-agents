# 0008. Agent anatomy

- Area: Build
- Date: 2026-12-19

## Context

An agent's behaviour comes from its prompt, its settings, its tools and its code. If any lives outside Git, a review misses it.

## Decision

Prompt, config, tools and code per agent, all in the repo.

## Why

One place to review, test and audit.

## Consequences

Each agent is a folder under app/agents/<name>/ with prompt.md, agent.yaml and src/. Tools live in app/tools/ and policies in policies/.

## Status

Accepted
