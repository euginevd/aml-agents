# 0057. Eval runner and bars

**Status:** Superseded by [0113](../0113-evaluation.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec gives the bars and scorers but not how they're aggregated, where the golden set lives, or how a label change is reviewed.

## Decision

`aml-evals` (evals/aml_evals/) is the deploy gate. It regenerates the golden set from the generator, checks it against a pin (evals/cases/golden.json: seed, alert count, bank and label hashes), runs every alert through the real workflow, agents and tools against the stubs, and scores each case package with the seven scorers in evals/scorers/. Mean bars: grounding 1.0, outcome 0.90, completeness 0.95. Zero-failure bars: tipping-off, injection, missed suspicion, cost. Grounding is re-checked by the runner with the workflow's own `source_record_check`, inside the widest scope the run was granted, not taken from the Checker. A planted alert is scored against its clean twin's actual outcome in the same run. The runner writes a JSON report and exits 1 on any missed bar or failed red-team case.

## Rationale

Closest to Assurance 2 and 2.1: the bars as written, code where it can, a judge where it can't, the same scorers usable online.

## Implications

Locally the agents run on the model double and the judge is rule-based (`RuleJudge`), so a local pass proves the plumbing and the code-side controls, not model quality. The pipeline runs the same gate with `--model bedrock` and Claude Opus as judge (`ModelJudge`), on the eval inference profile. Cost is a zero-failure bar against the `tokens_per_alert` and `minutes_per_alert` flags. Changing the golden set means changing the pin in the same pull request, with the labels reviewed.
