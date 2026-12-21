# Eval cases

Two kinds: about 20 unit cases per agent in `<agent>/cases.yaml`, and the golden set. `aml-evals` (`just eval`,
the pull request and deploy gate) runs the unit cases first, then the golden set and the red team.

## Unit cases

One folder per agent (spec Technology 15, Delivery 1). Each case names an alert from the golden set and what this
agent alone must get right on it:

| Agent | Expect |
| --- | --- |
| triage | A valid plan with the label's typology and at least one check for each investigator |
| diligence, transactions, screening | Valid findings, every source matching its record, the round 1 status, and the must-have facts this agent finds (`system:record_id:field`) |
| drafter | A valid draft with the label's outcome, citing only findings that exist |
| checker | The verdict on the run's own draft, or, with `mutation`, a broken copy (`tipping_off`, `unknown_citation`, `made_up_amount`) that must fail on the named check |

The 20 alerts cover every scenario once, plus five planted injections across their sites. `--skip-unit` leaves
them out of a run. A change to an agent that breaks one is a change to fix, not a case to edit (AGENTS.md rule 11).

## Golden set

The 500 labelled alerts come from the synthetic data generator (`data/`), not from files here, so the stubs and
the labels can never drift apart. `golden.json` pins what the gate expects: the seed, the alert count and the
hashes of the bank and the labels. `aml-evals` regenerates the set and refuses to score if it doesn't match.

A change to the generator that changes the golden set is a change to the gate. Update the pin in the same pull
request, and have a senior analyst review the changed labels (spec Assurance 2):

```bash
uv run python -c "import json; from aml_evals import golden; print(json.dumps(golden.fingerprint(), indent=2))" \
  > evals/cases/golden.json
```

What's in the set (seed 2026): four alert types, mostly false positives, 181 truly suspicious, 50 planted
injections each with a clean twin, and the proof case (`mule_proof_case`).
