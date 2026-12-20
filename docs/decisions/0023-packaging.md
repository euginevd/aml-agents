# 0023. Packaging

## Context

AgentCore Runtime runs containers, and the landing zone already signs and scans images.

## Decision

ARM64 container images, built once, scanned and signed, base images pulled through the ECR cache. The pipeline verifies each image's signature before deploy.

Same supply chain as the landing zone; no zip deploys.

## Consequences

Each agent has its own Dockerfile. The image build job is wired in the workflow but runs only once the vended roles exist.
