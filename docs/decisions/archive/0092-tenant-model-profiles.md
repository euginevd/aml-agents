# 0092. Tenants own their model profiles

**Status:** Superseded by [0108](../0108-models.md), 25 December 2026. Accepted 21 December 2026.

Supersedes [0052](0052-model-profiles.md).

## Context

The landing zone vended one application inference profile, `amla-<env>-syd`, on Sonnet. The app used it for its four Sonnet agents and built Haiku and Opus profiles of its own next to it, so model access came from two places, and asking the platform team for a profile per model per app doesn't scale. The spec now says tenants own their profiles: the landing zone approves models and the app builds what it uses (Decisions 5, Technology 3 and 14).

## Decision

The app builds one application inference profile per model it uses, `amla-<env>-syd-haiku`, `-sonnet` and `-opus`, each copied from its au. system profile and tagged through `default_tags`, in every mode, standalone included (`infra/models.tf`). Every agent calls the profile for the model its agent.yaml pins, passed as `AML_MODEL_PROFILE_ARN_<AGENT>`; there's no shared `AML_MODEL_PROFILE_ARN` and the runtime has no fallback. Nothing looks up a vended profile, and the sandbox no longer builds a stand-in for one. The online eval judge uses the app's own Opus profile.

## Rationale

The ask of the landing zone: Haiku, Sonnet and Opus on its approved-model list, which denies every other model by default, and the right for tenants to create profiles held only to their name prefix and the cost tags. Spend caps per profile come later.

## Implications

- One source of model access, in this repo, so a model change is one agent.yaml change and a plan shows the profile it needs.
- Until the landing zone grants profile creation, apply fails in a landing zone account (asked in the production guide). Its vended `amla-<env>-syd` can be retired.
- Each agent role can still reach only its own model's profile, so a Sonnet agent can't call Opus.
