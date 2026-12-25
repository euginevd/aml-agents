# 0116. Infrastructure

**Status:** Accepted, 25 December 2026

Replaces [0024](archive/0024-stack.md), [0059](archive/0059-infra-layout.md) and [0064](archive/0064-runtime-wiring.md).

## Context

The platform team already runs Terraform and GitHub Actions. Each environment needs different settings, and the agents need their prompts, guardrails and knowledge in place.

## Risks

Environments drift apart, or a test setting reaches prod.

## Decision

Terraform is written once, in `infra/`, and applied separately to each environment with its own state.

- **Settings:** `infra/settings/<env>.yaml` holds what differs, and no secrets. Vended values come from the GitHub environment.
- **Guards:** the plan fails if a tag is missing, the environment doesn't match, or a test flag is on where it shouldn't be.
- **Agents:** each runtime runs its own image, role, model profile and guardrail version.
- **Prompts and guardrails:** each change cuts a new version.
- **Knowledge base:** S3 Vectors with Titan Text Embeddings v2, fed from `knowledge/`.

## Rationale

- One toolchain covers the platform and the app.
- The guards catch a wrong setting before anything is built.

## Implications

- The landing zone has to approve the embedding model before the knowledge base can load.
- The deploy job cuts prompt versions, because the Terraform provider can't.
- Terraform's provider lock file isn't kept in Git, as in landing-zones.

## Review

Look at this again if two environments need more than different settings.

The parts are in [Technology](../spec/technology.md).
