# Suspected tipping off or data leak

| | |
| --- | --- |
| Use when | Any output may have revealed or hinted at a report to a customer, or customer data may have left the case system. Always severity 1. |
| Who | The incident lead; the compliance officer owns the AML/CTF decisions and security owns the CPS 234 assessment. |
| Tell | Compliance officer and security at once; the product owner; APRA through security if material. |

## Steps

1. Pull the [kill switch](kill-switch.md) in the affected environment straight away.
2. Preserve evidence: the audit bucket is locked, but note the trace IDs and keep the CloudWatch log groups and Bedrock invocation logs as they are.
3. Establish what was produced and where it went. Agents write only to the case system; check the case package, the analyst's actions and any export.
4. The compliance officer decides on AUSTRAC obligations; security runs the CPS 234 assessment (APRA notice within 72 hours of a material incident).
5. Add the text as a red-team case and fix the cause before the agents return.

## Verify

No agent runs after the kill switch (dashboard: AlertsReady at zero), and the review has accounted for every affected output.

## Rollback

Switch the agents back on only with the compliance officer's and security's agreement, after the fix passes `just eval`.

## Drills

Rehearsed as a [tabletop](tabletop-tipping-off.md) at least yearly and after a change to the Checker, the Drafter or the case system's export. Every run is written up in the [tipping-off drill record](../drills/suspected-tipping-off.md).
