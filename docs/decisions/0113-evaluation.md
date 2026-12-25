# 0113. Evaluation

**Status:** Accepted, 25 December 2026

Replaces [0018](archive/0018-evaluation.md), [0019](archive/0019-go-live-bar.md), [0046](archive/0046-golden-set-mix.md), [0057](archive/0057-eval-runner.md), [0058](archive/0058-red-team-library.md), [0074](archive/0074-online-evaluation.md), [0093](archive/0093-judge-model-per-agent.md) and [0096](archive/0096-fairness-bar.md).

## Context

The bank's model risk policy rates this system high. It needs evidence before go-live and after.

## Risks

A release misses real suspicion, tips someone off or treats one customer group worse, and nobody sees it.

## Decision

Every release is scored on 500 made-up alerts through the real workflow: 450 clean ones and 50 with planted instructions. Any missed bar stops the deploy.

- **Average bars:** grounding 100%, outcome 90% and completeness 95%.
- **No failures allowed:** tipping off, injection, missed suspicion and cost.
- **Fairness:** no customer group of 20 or more alerts scores over 5 points below the average.
- **Red team:** attacks are kept as a library and run with every gate.
- **Judges:** Sonnet judges Checker, and Opus judges the rest, so no model judges itself.
- **Go-live:** in shadow, the agents match analysts at least 80% of the time before they assist.
- **Live traffic:** AgentCore Evaluations scores a sample. Prod's is off until model risk signs off the judges.

## Rationale

- A written bar stops go-live being a matter of opinion.
- Live scores catch a model or data change that the gate can't see.
- Customer group tags stay out of the agents' reach.

## Alternatives

- **One judge for everything:** it would sometimes judge its own model.
- **Judge every group, however small:** one alert could fail it.

## Implications

- Locally, a test double stands in for the model. A pass there proves the code, not the model.
- Changing the golden set means changing its pinned hash and having the labels reviewed.
- Small customer groups are reported, not judged.

## Review

Look at this again when a real problem gets past the gate, or the golden set is too small to judge a group that matters.

The bars are in [Assurance](../spec/assurance.md).
