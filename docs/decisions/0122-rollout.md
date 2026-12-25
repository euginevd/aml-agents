# 0122. Rollout

**Status:** Accepted, 25 December 2026

Replaces [0029](archive/0029-alert-types.md), [0095](archive/0095-retail-pilot-with-haiku-closures.md) and [0103](archive/0103-mid-size-bank.md).

## Context

Reef Bank is a mid-size bank owned by Reef Financial Group, with about 2 million customers and 500 alerts a day. Running every alert through the agents could cost more than prod's budget.

## Risks

The agents reach more customers than their results or the budget support.

## Decision

Prod starts as a pilot: retail banking only, about 300 alerts a day.

- **Alert types:** structuring, money mule, rapid pass-through and high-risk overseas transfer. Structuring goes first.
- **Business line:** the case system sends it with each alert. One outside the pilot goes straight to the analyst.
- **Cheaper closures:** when Triage reads an alert as a likely false positive, Haiku drafts the closure instead of Sonnet. Checker and the analyst still review it.

## Rationale

- The four types match a real monitoring queue. Sanctions name matches are a separate one in real banks.
- A wrong first read changes only which model drafts, not the evidence or who decides.

## Implications

- Growing the pilot is a flag change, once the assisted stage has held for three months and an alert costs under A$1.50.
- A case system that doesn't send the business line has its events refused.
- Missed suspicion on Haiku's drafts is the number to watch in shadow.
- The budget may not cover the pilot ([0120](0120-monitoring-and-cost.md)).

## Review

Look at this again when shadow ends, to settle the pilot's size.

The plan is in [Operations](../spec/operations.md).
