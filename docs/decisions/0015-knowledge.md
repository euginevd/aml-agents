# 0015. Knowledge

## Context

A vector store of customer records would be a second, unaudited copy of restricted data.

## Decision

Bedrock Knowledge Bases for policy and typology guides only.

Evidence comes from systems of record through tools, never from a vector store.

## Consequences

knowledge/ holds the fictional bank's AML program, typology guides and AUSTRAC narrative guidance. The pipeline loads it; nothing writes to it at run time.
