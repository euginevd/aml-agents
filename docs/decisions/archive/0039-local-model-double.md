# 0039. Local model double

**Status:** Superseded by [0118](../0118-test-systems.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec runs pull request evals in aml-agents-dev through the GitHub OIDC role. That account doesn't exist yet.

## Decision

Local tests and evals run the agents against a deterministic model double, not Bedrock. The double lives outside app/ (in the stubs package, `aml_stubs.model`), reads only what the real model would see, and never reads labels.

## Rationale

No cloud credentials are configured and nothing deploys yet, but the workflow, tools, schemas, scorers and gates still need an end-to-end test.

## Implications

`just eval` scores the plumbing and the code-side controls (grounding, schema checks, fact-matching, injection handling, tool scoping) on all 500 golden alerts. It doesn't measure real model quality. `evals/run.sh --live` runs the same scorers against Bedrock once the test account exists, and that run becomes the deploy gate.
