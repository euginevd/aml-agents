# 0095. Retail pilot with Haiku closures

**Status:** Superseded by [0122](../0122-rollout.md), 25 December 2026. Accepted 21 December 2026.

Prod's budget is now A$10,000 a month, not US$10,000 ([0104](0104-prod-budget.md)).

## Context

At full volume the agents cost well over prod's US$10,000 a month, so prod starts as a pilot: retail banking only, about 300 alerts a day, with Haiku writing the closure rationale for likely false positives (Operations 4, Decisions 5). Nothing in the repo knew an alert's business line, and Triage gave no first read that could say "likely false positive".

## Decision

1. Business line: alerts carry `business_line` (`retail`, `business` or `wealth`), and the case system sends it on `alert.assigned`, where it's now required. The generator sets it from the customer: retail for individuals, business banking for businesses. Intake sends an alert whose line isn't in `business_lines` (decision 0094) straight to the analyst with a banner, and every later step checks again, like the alert-type switch, so a line switched off mid-run ends on the manual path.
2. Triage's plan gains `assessment`: `likely_false_positive` or `needs_review`. Its prompt says to pick needs\_review when unsure, and that the read never closes anything.
3. The Drafter's agent.yaml lists a second model, `closure_model` (Haiku). When `haiku_closures` is on and the plan says likely\_false\_positive, the workflow asks the Drafter's runtime for that model; the runtime calls the app's Haiku profile through `AML_MODEL_PROFILE_ARN_DRAFTER_CLOSURE`, which only the Drafter's role may use. Same prompt, schema and limits. The Drafter's prompt now says to recommend from the findings even when the plan reads likely false positive.
4. The Checker still checks every draft, Haiku's included, and the analyst still decides.

## Implications

- The pilot's scope and its cheaper closures are both flags, so scaling up is a flag change once the assisted gate holds three months and cost per alert stays under A$1.50.
- A wrong likely\_false\_positive only changes the model that drafts; the evidence, the Checker and the analyst are unchanged. Missed suspicion on Haiku-drafted alerts is the number to watch in shadow (tripwire in decision 0098).
- `business_line` is a required field on the intake event: a case system that doesn't send it has its events refused.
- Prompt versions: Triage 2, Drafter 3. The plan schema change means the model double and examples changed with it.
