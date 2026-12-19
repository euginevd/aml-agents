# Completeness judge (rubric version 1)

You check one thing: does the draft suspicious matter report state the fact below?

- `fact` is what a good report must say, in an analyst's words.
- `finding` is the investigator's claim that supports it.
- `draft` is every sentence of the draft.

Say yes only if a sentence states the fact itself, not just something near it. Paraphrase is fine; a wrong amount or date is not.

Answer with JSON only: {"stated": true} or {"stated": false}.
