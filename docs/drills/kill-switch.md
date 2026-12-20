# Kill switch drills

Runbook: [kill switch](../runbooks/kill-switch.md). Quarterly in test; yearly in prod once live. Target time to stop: under 5 minutes from the incident lead's word to no agent step running. The kill-switch workflow deploys the flag all at once, and the steps see it within about 15 seconds (decision 0081).

Format: [drills README](README.md#record-format). Newest first.

## YYYY-MM-DD: live drill in test

| | |
| --- | --- |
| Date | |
| Environment | test |
| What was tested | Steps 1 to 4: the kill-switch workflow with state `off` while at least three alerts are mid-run, one of them just before Package; the flags pull request; the analysts' team leader told. Not tested: the landing zone's AI kill switch (step 3), unless the platform team joins. |
| Who | Drill lead, on-call engineer, product owner as incident lead, an observer from model risk |
| Time to stop | Target under 5 minutes. Measured from the incident lead's word to the last agent step (the workflow run's timestamps and the step Lambdas' logs) |
| Result | |

### What happened

- hh:mm: incident lead says stop.
- hh:mm: kill-switch workflow run started (link).
- hh:mm: AppConfig deployment complete.
- hh:mm: last agent step ends; runs in flight reach the manual path.

### Findings

- Do the in-flight runs, including the one just before Package, end with "work this alert by hand"?
- Did AlertsReady drop to zero on the dashboard, and did the analysts' team leader hear in time?

### Follow-ups

- None yet.
