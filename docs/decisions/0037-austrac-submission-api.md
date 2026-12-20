# 0037. AUSTRAC submission API

## Context

This was the spec's one open question.

## Decision

No AUSTRAC submission API is used. The analyst lodges each SMR in AUSTRAC Online, by web form or file upload.

None is public yet, and a person still presses submit even if one arrives.

## Consequences

The case system builds the SMR file (schemas/smr.v1.json) for the analyst to upload. Revisit if AUSTRAC announces an API.
