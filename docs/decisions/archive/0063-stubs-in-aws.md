# 0063. Stubs in dev and test

**Status:** Superseded by [0118](../0118-test-systems.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec puts the case system's data in DynamoDB and its front end on CloudFront, which would add a public endpoint to dev and test.

## Decision

With `stubs` on, the four stub systems run as Lambda functions from one image behind a private REST API whose resource policy admits only the app's VPC; the tools and workflow reach them at `<invoke URL>/<system>`. The case system stub puts alert.assigned on the app's intake bus and returns the analyst's decision with SendTaskSuccess. Its alerts, packages and decisions live in the function's memory, so it runs with a concurrency of one. The case system web app is built only for the sandbox, which is parked.

## Rationale

Closest to Platform 5 (stub APIs on API Gateway and Lambda) while keeping AGENTS.md's rule of no public endpoints.

## Implications

A private API needs the execute-api interface endpoint, which isn't on the landing zone's list in Platform 7; that's an ask to the platform team before dev can run end to end. A cold start resets the case system stub to the synthetic bank, which is fine for synthetic data but means a run spanning a cold start loses its alert state. Moving its state to DynamoDB is the follow-up if dev needs longer runs.
