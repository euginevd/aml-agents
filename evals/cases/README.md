# Golden set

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
