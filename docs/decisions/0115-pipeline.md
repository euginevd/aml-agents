# 0115. Pipeline

**Status:** Accepted, 25 December 2026

Replaces [0023](archive/0023-packaging.md), [0043](archive/0043-deploy-matrix.md), [0067](archive/0067-pipeline.md), [0069](archive/0069-policy-checks-off.md) and [0099](archive/0099-code-owners.md).

## Context

The landing zone already has a pipeline template, signs its images and runs policy checks. This repo has one maintainer and no live accounts yet.

## Risks

An untested or altered build reaches prod, or one person approves their own change.

## Decision

One workflow follows the landing zone's template. Every pull request runs the checks, tests and evals, and a merge deploys dev, then test.

- **Prod:** the job is written and switched off.
- **Images:** ARM64 containers, built once, scanned and signed. The signature is checked before a deploy.
- **Policy checks:** Checkov, OPA, security and workflow scans are written, and ship as `.disabled` files. Renaming one switches it on.
- **Code owners:** in a real rollout, each path belongs to a bank team that has to review it. Here, every path goes to the repo's owner.

## Rationale

- The supply chain is the same as the landing zone's.
- Every agent change needs passing evals, so they run before a merge too.

## Implications

- Nothing has run against AWS. The cloud jobs skip themselves until the landing zone sets the repo's variables.
- Switching prod on takes a code change and required reviewers on the prod environment.
- Separation of duties is written down, but one person holds every role here.

## Review

Look at this again when the accounts are live, or a second person joins.

The stages are in [Delivery](../delivery.md).
