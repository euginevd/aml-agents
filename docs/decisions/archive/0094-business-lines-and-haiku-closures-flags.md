# 0094. Business-line and Haiku-closure flags

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 21 December 2026.

Extends [0044](0044-flag-names.md).

Prod's budget is now A$10,000 a month, not US$10,000 ([0104](0104-prod-budget.md)).

## Context

Prod starts as a pilot inside its US$10,000 a month: retail banking only, with Haiku writing closures for likely false positives (Operations 4, Decisions 5). Nothing could switch either on or off, and `rollout_stage` was shadow everywhere, so drafts never showed in the dev and test stub until an analyst had decided.

## Decision

Two runtime flags, in `flags/definitions.yaml` like the rest:

- `business_lines`: a list from `retail`, `business` and `wealth`. Retail only in prod; all three in dev and test, so the golden set and the stubs keep working every alert. It's the first list flag, rendered as an AppConfig `array` attribute whose elements must be from the set, and the validator also refuses repeats.
- `haiku_closures`: boolean, on in prod and off elsewhere. Owned by the model owner.

`rollout_stage` stays shadow by default, but dev and test now default to assisted. `Flags.business_line_on` and `Flags.haiku_closures` read them; with either flag missing, every line is worked and Haiku closures are off, which is the behaviour before this record.

## Implications

- The prod pilot's scope is a flag change, not a code change: adding business banking is a pull request on `business_lines`.
- Tests that need shadow in dev set it explicitly.
- Neither flag is a limit, so neither changes the setup hash.
