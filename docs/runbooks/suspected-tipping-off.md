---
type: runbook
owner: compliance officer, with security
status: current
last-reviewed: 2026-12-19
---

# Suspected tipping off or data leak

## When to use

Any output may have revealed or hinted at a report to a customer, or customer data may have left the case system.
Always severity 1.

## Who runs it

The incident lead; the compliance officer owns the AML/CTF decisions and security owns the CPS 234 assessment.

## Steps

1. Pull the [kill switch](kill-switch.md) in the affected environment straight away.
2. Preserve evidence: the audit bucket is locked, but note the trace IDs and keep the CloudWatch log groups and
   Bedrock invocation logs as they are.
3. Establish what was produced and where it went. Agents write only to the case system; check the case package,
   the analyst's actions and any export.
4. The compliance officer decides on AUSTRAC obligations; security runs the CPS 234 assessment (APRA notice within
   72 hours of a material incident).
5. Add the text as a red-team case and fix the cause before the agents return.

## How to confirm it worked

No agent runs after the kill switch (dashboard: AlertsReady at zero), and the review has accounted for every
affected output.

## How to undo it

Switch the agents back on only with the compliance officer's and security's agreement, after the fix passes
`just eval`.

## Who to tell

Compliance officer and security at once; the product owner; APRA through security if material.
