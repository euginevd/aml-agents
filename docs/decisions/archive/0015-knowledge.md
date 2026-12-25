# 0015. Knowledge

**Status:** Superseded by [0109](../0109-prompts-and-knowledge.md), 25 December 2026. Accepted 19 December 2026.

## Context

A vector store of customer records would be a second, unaudited copy of restricted data.

## Decision

Bedrock Knowledge Bases for policy and typology guides only.

## Rationale

Evidence comes from systems of record through tools, never from a vector store.

## Implications

knowledge/ holds the fictional bank's AML program, typology guides and AUSTRAC narrative guidance. The pipeline loads it; nothing writes to it at run time.
