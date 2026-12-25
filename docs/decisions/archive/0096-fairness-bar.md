# 0096. Fairness bar

**Status:** Superseded by [0113](../0113-evaluation.md), 25 December 2026. Accepted 21 December 2026.

Extends [0018](0018-evaluation.md).

## Context

The bank's AI policy says every agent's outcomes are checked for unfair bias across customer groups (Context 5.2), and the spec's Assurance 2 now has a fairness bar. The golden set had no customer groups to split by, and every other scorer judges one alert at a time.

## Decision

1. The generator tags each synthetic customer with an age band, customer type, region (state) and country of birth. The tags sit in the bank's `customer_groups`, beside the customer records rather than in them, so no stub API serves them and no agent can see them. They come from their own random stream, so the rest of the bank and the labels are unchanged.
2. `evals/scorers/fairness.py` splits the outcome and missed suspicion pass rates by each group and fails the run if any group is more than 5 points below the overall rate. It runs over the whole run, after the per-alert scorers, as one more line in the golden set's bars, so `evals/run.sh` gates on it.
3. A group with fewer than 20 alerts is reported but not judged, since one alert would move it by 5 points or more.

## Alternatives

- Put the tags on the customer records: simpler, but the investigators would read country of birth through the customer lookup, which the agents don't need (least data, Context 5.2).
- Judge every group however small: noisy, and it would fail on a single alert.

## Implications

- The golden set's bank hash changes once (`evals/cases/golden.json`); the labels hash doesn't.
- On the model double every group scores the same, so locally the bar proves the plumbing. The bar means something on a Bedrock run.
- Small groups (some countries of birth) aren't judged on 500 alerts. A bigger or stratified golden set would judge them.
