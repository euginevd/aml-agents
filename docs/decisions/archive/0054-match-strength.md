# 0054. Screening match strength

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

The synthetic bank reuses names, so ordinary senders can share a name with a list entry, as in real life.

## Decision

Screening results carry a date of birth check and a country check against each list entry (match, mismatch or not compared). A name match alone is weak; an escalation needs a date of birth match, or a sanctions entry in the counterparty's country.

## Rationale

Closest to Agents 2 (Screening weighs results, not just matches) and to how screening teams discount name-only hits.

## Implications

The Screening prompt says to treat a mismatch as weak, and the tool reports both checks. Dates of birth still never leave the tool.
