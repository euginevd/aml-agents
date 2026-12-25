# 0023. Packaging

**Status:** Superseded by [0115](../0115-pipeline.md), 25 December 2026. Accepted 19 December 2026.

## Context

AgentCore Runtime runs containers, and the landing zone already signs and scans images.

## Decision

ARM64 container images, built once, scanned and signed, base images pulled through the ECR cache. The pipeline verifies each image's signature before deploy.

## Rationale

Same supply chain as the landing zone; no zip deploys.

## Implications

Each agent has its own Dockerfile. The image build job is wired in the workflow but runs only once the vended roles exist.
