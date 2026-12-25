# 0037. AUSTRAC submission API

**Status:** Superseded by [0121](../0121-suspicious-matter-reports.md), 25 December 2026. Proposed 19 December 2026.

## Context

This was the spec's one open question.

## Decision

No AUSTRAC submission API is used. The analyst lodges each SMR in AUSTRAC Online, by web form or file upload.

## Rationale

None is public yet, and a person still presses submit even if one arrives.

## Implications

The case system builds the SMR file (schemas/smr.v1.json) for the analyst to upload. Revisit if AUSTRAC announces an API.
