# 0048. Scope rule for leads

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec doesn't say whether a party lead includes the party's accounts, or who widens the scope.

## Decision

A tool call may touch only the alert's customer and accounts plus leads the workflow accepted from earlier rounds. A customer lead brings that customer's accounts into scope; an account lead brings that account alone. Tools that reach a record not in scope (a transfer to another customer at this bank) return it as a suggested lead instead of reading it.

## Rationale

Closest to Agents 7 ("parties on the alert plus leads raised in this run") while still letting the Transactions agent follow money hop by hop, which Agents 5 needs for the proof case.

## Implications

Only the workflow widens scope, between rounds, from leads that cite a finding. Agents never widen it themselves, and the harness drops any lead that no tool returned that round in a structured field, so an ID planted in a payment reference or note can't become a lead. A dropped lead shows as an open question. The same check runs in the tools, as the Cedar `in_scope` context, and again on what comes back (a transaction must belong to an in-scope account).
