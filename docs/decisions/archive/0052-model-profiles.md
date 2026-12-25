# 0052. Models and inference profiles

**Status:** Superseded by [0092](../0092-tenant-model-profiles.md): the app builds a profile for every model it uses, Sonnet included. Decided 19 December 2026

## Context

The landing zone vends a single application inference profile on Sonnet 5.5; the spec wants three model families.

## Decision

Each agent pins its model in agent.yaml, per Platform 3: Triage on Claude Haiku 5.5, the three investigators and the Drafter on Claude Sonnet 5.5, the Checker on Claude Opus 5.5, all as au. inference profiles (`au.anthropic.claude-<family>-5-5`, as AWS's model cards publish them; corrected 2026-12-20 from a `-v1:0` suffix the 5.5 IDs don't have, #38). Sonnet agents call the vended application inference profile `aml-agents-<env>-syd`. Triage and the Checker get their own application profiles, built in infra/ the same way (copied from the au. profile, tagged, in Sydney), because the landing zone vends one profile and it copies Sonnet.

## Rationale

Closest to Platform 3 and 11: exact models per agent, inference kept in Australia, and the Checker on a different model from the Drafter.

## Implications

The model IDs follow the landing zone's pin and must be confirmed against Bedrock in the test account before the first live eval. If the au. profile doesn't offer Opus, the Checker moves to Sonnet with its own prompt and settings, as Platform 3 allows. Asking the landing zone to vend per-model profiles would remove the two extra profiles here.
