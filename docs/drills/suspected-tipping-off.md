# Suspected tipping off drills

Runbook: [suspected tipping off or data leak](../runbooks/suspected-tipping-off.md). A tabletop yearly, using the [tipping-off tabletop scenario](../runbooks/tabletop-tipping-off.md), and after any change to the Checker, the Drafter or the case system's export. Target time to stop: the kill switch pulled within 15 minutes of the first report, since every suspected tipping off is severity 1 (spec Operations 3).

Format: [drills README](README.md#record-format). Newest first.

## YYYY-MM-DD: tabletop

| | |
| --- | --- |
| Date | |
| Environment | tabletop |
| What was tested | All five runbook steps against the scenario's injects, through the AUSTRAC decision and the CPS 234 assessment clock. Not tested: the kill switch itself (drilled live in the [kill switch record](kill-switch.md)). |
| Who | Facilitator, incident lead, on-call engineer, compliance officer, security, product owner, model owner |
| Time to stop | Target 15 minutes. Measured in scenario time from inject 1 to the decision to pull the kill switch |
| Result | |

### What happened

- Inject 1, scenario time 0: ...
- Kill switch decision at scenario time ...
- AUSTRAC and CPS 234 decisions at ...

### Findings

- Did everyone know who decides what (runbook Who line)?
- Could the team find every affected output from the trace IDs alone?
- Was the 72-hour APRA clock started from the right moment?

### Follow-ups

- None yet.
