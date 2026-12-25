# 0064. Runtime wiring

**Status:** Superseded by [0116](../0116-infrastructure.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec doesn't say how runtimes get their settings, how prompts reach Prompt Management, or which vector store the knowledge base uses.

## Decision

Each AgentCore Runtime runs its own image as its vended role, in the vended subnets, with its model profile, guardrail version, prompt ARN, memory ID and workload identity name in its environment; investigators also get the Gateway URL. A policy named `aml-agents-<env>-runtime` is added to each vended role for what the landing zone's policy doesn't cover: pulling its image, its logs, traces and metrics, applying its guardrail, reading its prompt, and the key. Guardrails are built from policies/guardrails/*.yaml with a new version cut whenever one changes. Prompts are published to Bedrock Prompt Management under agent.yaml's version; the provider can't cut prompt versions, so the deploy job does. The policy knowledge base uses S3 Vectors and Titan Text Embeddings v2, fed from knowledge/ through the artefacts bucket. Step Lambdas, the tools Lambda and the stubs are ARM64 container images; the workflow images carry the AppConfig Lambda extension, since container images can't take it as a layer.

## Rationale

Closest to Platform 1, 3, 8 and 11, and decisions 0009, 0015 and 0050.

## Implications

Adding a policy to a vended role changes nothing the landing zone owns and is removed with this repo's state. The embedding model must be on the landing zone's approved-model list (GR-13) before the knowledge base can sync; that's an ask. Online evaluations (AgentCore Evaluations) are left for the live eval work, since they need a judge configuration agreed with the model owner.
