# 0014. Endpoint

**Status:** Superseded by [0108](../0108-models.md), 25 December 2026. Accepted 19 December 2026.

## Context

Mantle adds OpenAI-compatible APIs and server-side tools such as web search, which this design doesn't want.

## Decision

bedrock-runtime, not bedrock-mantle.

## Rationale

AWS's recommendation for new apps; Mantle's extras aren't needed.

## Implications

Agents use the Converse API. Revisit if a model the bank needs is only offered on Mantle.
