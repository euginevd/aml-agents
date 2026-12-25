# 0038. Build order and local exit tests

**Status:** Withdrawn 25 December 2026: the build order is finished. Accepted 19 December 2026.

## Context

The landing zone's test account, agent identities and network vending aren't built yet, so nothing can deploy to dev.

## Decision

Build in the order Eugine set for this repo (docs, contracts, data and stubs, tools and policies, agents, workflow, evals, infra and operations, hand-over), and run each phase's exit test locally.

## Rationale

The spec's Overview 7 puts the skeleton first and the docs last and runs exit tests in dev, but the skeleton already exists and the landing zone's test account doesn't. Docs first means every later phase can point at them.

## Implications

Exit tests use mocked AWS providers, `terraform test`, the stubs and synthetic data. 'Passes in dev' becomes 'passes locally' until the account exists; the pipeline's dev and test deploys are wired and will run the same checks there.
