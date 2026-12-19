---
type: runbook
owner: platform team, with the model owner
status: current
last-reviewed: 2026-12-19
---

# Roll back an agent, prompt or model version

## When to use

A release made drafts worse, or an incident points at a recent prompt, model or agent change.

## Who runs it

The on-call engineer raises the pull request; the model owner approves; the pipeline deploys.

## Steps

1. Find the last good release: the case package lists every agent's version, prompt version and model
   (`versions`), and each run's documents are in the audit bucket under `runs/<alert>/<trace>/`.
2. Revert the commits since that release (`git revert <sha>..HEAD`) in a pull request. For a prompt, that restores
   `prompt.md` and the hash and version in `agent.yaml`; for a model, the `model` block.
3. The pull request runs `just eval`; merge once it passes. The deploy rebuilds the images at the reverted commit,
   publishes the prompt, and starts new versions in shadow in prod.
4. Images are immutable and tagged by commit, so an urgent rollback can redeploy an earlier commit's images by
   re-running that commit's deploy job.

## How to confirm it worked

Each runtime's `AML_PROMPT_ARN`, guardrail version and image tag match the good release (AgentCore console, the
runtime's configuration), and new packages list the old versions.

## How to undo it

Revert the revert, through the same gate.

## Who to tell

The model owner and the compliance officer; the next monthly model risk report records it.
