# 0108. Models

**Status:** Accepted, 25 December 2026

Replaces [0013](archive/0013-models.md), [0014](archive/0014-endpoint.md), [0026](archive/0026-inference.md) and [0092](archive/0092-tenant-model-profiles.md).

## Context

Triage is a narrow job, while investigating and drafting need reasoning. Restricted data and model calls must stay in Australia.

## Risks

Customer data leaves Australia, or a model marks its own work.

## Decision

Haiku for Triage, Sonnet for the three investigators and Drafter, and Opus for Checker. The retail pilot also uses Haiku for some closures ([0122](0122-rollout.md)).

- **In Australia:** every call uses Bedrock's Australian inference profile, across Sydney and Melbourne.
- **Endpoint:** `bedrock-runtime`, not `bedrock-mantle`.
- **Profiles:** the app builds one application inference profile per model. Each agent's role can reach only the profiles its agent uses.

## Rationale

- Cheaper models go where it's safe, and a different model checks the draft.
- Two regions give spare capacity while data stays in Australia.
- One source of model access in this repo means a model change is one line in `agent.yaml`.

## Alternatives

- **Profiles vended by the landing zone:** asking the platform team for one per model per app doesn't scale.
- **`bedrock-mantle`:** its extras, such as web search, aren't wanted here.

## Implications

- The landing zone has to approve Haiku, Sonnet and Opus, and let apps create profiles. Until it does, a deploy to its accounts fails.
- If Opus isn't offered in Australia, Checker falls back to Sonnet with its own prompt and settings.

## Review

Look at this again if a model the bank needs is only on `bedrock-mantle`, or a new model comes out.

The setup is in [Technology](../spec/technology.md).
