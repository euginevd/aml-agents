# 0053. Agent harness

**Status:** Superseded by [0105](../0105-agents.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec doesn't say how the limits in Platform 13 are enforced, or who fills in IDs and versions.

## Decision

All six agents share one harness, `aml_runtime` in app/runtime/: it loads agent.yaml and prompt.md, builds the Strands agent and its model (Bedrock with the agent's guardrail, or the local double), enforces the limits and checks the output. Agents answer with JSON in a fenced block; code fills in the alert ID, round, schema name, versions and status, validates the result, and asks once more if it fails (Agents 9). Leads must cite a finding, finding IDs must carry the agent's code and round, and the Drafter can cite only findings it was given. agent.yaml pins the prompt's SHA-256, so a prompt change that doesn't bump the prompt version fails the tests.

## Rationale

Agents 4 says each agent is a prompt, a config, tools and code. Keeping the shared parts in one place means a limit or output rule can't drift between agents.

## Implications

The tool call limit is counted in the harness under a lock (Strands can run a batch of calls at once), the token cap and a model-call ceiling in a wrapper around the model. When a limit stops an investigator, one last call collects what it found so far and the findings are marked incomplete. The model never sets IDs, versions or status.
