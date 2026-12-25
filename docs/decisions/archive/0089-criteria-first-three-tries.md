# 0089. Criteria first, three tries

**Status:** Superseded by [0114](../0114-releases.md), 25 December 2026. Accepted 20 December 2026.

## Context

The bars lived in code (`scorers.BARS`), so nobody signed what a release would be judged against, and the bars could in principle be read after seeing the results. Each golden alert and red-team case ran once. A real model isn't deterministic: a red-team attack that works one time in three passes a single run two times in three, and a golden case can fail once on noise.

## Decision

1. Each release version has acceptance criteria, `releases/criteria/<version>.yaml`, written and signed by model risk and compliance before the eval run that judges it. They hold the Assurance 2 bars, the repeat rules below, the red team's runs, and decision 0019's 80% shadow match before assisted.
2. `evals/run.sh` reads the version's criteria and scores against them. No criteria file stops the run (exit 2); a release run on Bedrock with unsigned criteria stops (exit 1). Local and model double runs use unsigned criteria and say so in the report, which records the criteria file, its hash and whether it was signed.
3. Criteria can only tighten the spec: the loader refuses a mean bar below the spec's, a zero bar turned into a mean, fewer than three runs, or looser repeat rules. `scorers.BARS` stays as that floor.
4. Red team: every case runs three times and holds only if all three hold.
5. Golden set: a case that fails any scorer on its first run runs twice more. For grounding, outcome, completeness and cost it counts as failing only if it fails 2 of 3. For tipping-off, injection and missed suspicion it fails on any 1 of 3 (the owner's call on 20 December 2026: those bars allow zero failures, and a leak in one run of three is a leak).
6. The release gate (decision 0088) refuses a record whose criteria aren't signed by both roles, or were signed after the eval run.

## Alternatives

- 2 of 3 for every golden bar, as first asked: simpler, but it would let a tipping-off leak in one run of three pass a zero-failure bar.
- Run every golden case three times: triples the gate's cost to learn nothing new about cases that pass.

## Implications

- The red team takes three times as long: about two and a half minutes more on the model double. Golden reruns cost only for cases that fail their first run, so a passing release pays nothing extra.
- Every version bump needs a criteria file before `just eval` will run. Copying the last version's file is the usual start.
- On the model double every run is the same, so the repeats only show their worth on a real model; the tests use a model that falls for an attack once in three.
