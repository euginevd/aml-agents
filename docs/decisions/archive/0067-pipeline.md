# 0067. Pipeline and images

**Status:** Superseded by [0115](../0115-pipeline.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec lists the pipeline stages but not how images are built, how vended IDs the landing zone doesn't publish reach Terraform, or how prod is held back.

## Decision

One workflow, deploy, follows the landing zone's team-repo template. On every pull request and push it runs `just check`, `just test` and `just eval`. On a pull request it plans the first environment with the vended plan role. On a push to main it deploys dev then test, one at a time, with the vended deploy role. A deploy-prod job is wired the same way but switched off with `if: false`. Both cloud jobs skip themselves until the landing zone has set the repo's variables. Deploying runs infra/scripts/deploy.sh: create the image repositories, build and push every image for linux/arm64 tagged with the commit, apply, cut a prompt version per agent, and re-sync the knowledge base. The scripts set the commit tag from the commit SHA, since TAGS_JSON has the other seven, and look up the gateway and memory IDs by name. Images: app/agents/Dockerfile (one per agent, on port 8080 for AgentCore Runtime), app/Dockerfile.lambda (workflow steps, deadline watch and tools) and stubs/Dockerfile (the bank generated at build from the fixed seed, without the golden-set labels). The build stage runs on the build machine and installs arm64 wheels, so nothing is emulated.

## Rationale

Closest to Delivery 2 and 4 and the landing zone's templates/team-repo deploy workflow, with the evals gate in front of every deploy as AGENTS.md asks.

## Implications

Nothing has run against AWS: the scripts and workflow are checked by shellcheck, actionlint, zizmor and tests/pipeline, and the images by installing their requirements locally for arm64. Evals also run on pull requests, a step beyond the template, because every agent change needs passing evals. Switching prod on means removing `false &&` and adding required reviewers to the prod environment. Terraform providers come from the public registry in the pipeline; a lock file is generated there.
