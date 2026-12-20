# 0014. Endpoint

## Context

Mantle adds OpenAI-compatible APIs and server-side tools such as web search, which this design doesn't want.

## Decision

bedrock-runtime, not bedrock-mantle.

AWS's recommendation for new apps; Mantle's extras aren't needed.

## Consequences

Agents use the Converse API. Revisit if a model the bank needs is only offered on Mantle.
