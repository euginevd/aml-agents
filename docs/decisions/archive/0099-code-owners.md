# 0099. Code owners by team in a real rollout

**Status:** Superseded by [0115](../0115-pipeline.md), 25 December 2026. Accepted 21 December 2026.

## Context

The spec (Technology 9) says each path belongs to a team: the model owner signs off prompts and evals, compliance the knowledge base and SMR format, security Cedar rules and guardrails, the platform team infra and pipelines. This repo has one maintainer.

## Decision

In a real rollout, `.github/CODEOWNERS` maps each path to the bank's owning GitHub team, and branch protection blocks a merge until that team has reviewed it. It isn't set up here: every path resolves to the repo owner, who reviews everything. CODEOWNERS already names the team each section would go to in a comment above it, so a bank swaps the owner for those teams and turns on required code-owner review. No CODEOWNERS change.

## Alternatives

- Set up teams and branch protection in this repo: it has one maintainer, so every review would still be the same person.

## Implications

- The separation of duties in AGENTS.md section 2 is written down but enforced only by one person here. The release records (decision 0088) still need people in each role to sign.
- A bank adopting the repo creates the teams and the branch protection rule before the first merge.
