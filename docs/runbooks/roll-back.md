# Roll back an agent, prompt or model version

| | |
| --- | --- |
| Use when | A release made drafts worse, an incident points at a recent prompt, model or agent change, or the `setup-drift` alarm fired. |
| Who | The on-call engineer raises the pull request; the model owner approves; the pipeline deploys. |
| Tell | The model owner and the compliance officer; the next monthly model risk report records it. |

## Steps

1. Find the last good release: the case package lists every agent's version, prompt version and model (`versions`), and each run's documents are in the audit bucket under `runs/<alert>/<trace>/`.
2. Revert the commits since that release (`git revert <sha>..HEAD`) in a pull request. For a prompt, that restores `prompt.md` and the hash and version in `agent.yaml`; for a model, the `model` block.
   A revert that also brings back the old version in `pyproject.toml` matches that version's pinned setup hash. A partial revert is a new setup, so bump the version and run `just setup-hash` (decision 0087). For the `setup-drift` alarm, first compare the `deployed_setup_hash` in the workflow's `setup_checked` log lines with the release's: a limit changed in AppConfig goes back through a pull request to `flags/`.
3. The pull request runs `just eval`; merge once it passes. The deploy rebuilds the images at the reverted commit, publishes the prompt, and starts new versions in shadow in prod.
4. Images are immutable and tagged by commit, so an urgent rollback can redeploy an earlier commit's images by re-running that commit's deploy job.

## Verify

Each runtime's `AML_PROMPT_ARN`, guardrail version and image tag match the good release (AgentCore console, the runtime's configuration), and new packages list the old versions.

## Rollback

Revert the revert, through the same gate.
