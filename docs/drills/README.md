# Drills

Proof that the runbooks work when people follow them under time pressure. One file per drilled runbook, with its entries newest first. Spec Operations 5 sets how often: the kill switch quarterly, fail-over twice a year. The tipping-off runbook gets a tabletop at least yearly and after any change to the Checker, the Drafter or the case system's export ([tabletop scenario](../runbooks/tabletop-tipping-off.md)).

| Drill record | Runbook | How often |
| --- | --- | --- |
| [Kill switch](kill-switch.md) | [Kill switch](../runbooks/kill-switch.md) | Quarterly, in test; yearly in prod once live |
| [Suspected tipping off](suspected-tipping-off.md) | [Suspected tipping off or data leak](../runbooks/suspected-tipping-off.md) | Tabletop yearly, and after a change to the Checker, the Drafter or the case system's export |

Nothing has been deployed, so no drill has run yet. Each record holds a first entry to fill in.

## Record format

Every entry is a level-two heading, `## YYYY-MM-DD: <kind>`, where kind is `live drill in <environment>`, `tabletop` or `walk-through`, followed by this table and three sections:

| Field | What goes in it |
| --- | --- |
| Date | The day the drill ran |
| Environment | dev, test or prod; "tabletop" for a discussion exercise |
| What was tested | The runbook steps exercised, and anything left out |
| Who | The roles that took part: drill lead, on-call engineer, observers |
| Time to stop | From the decision to stop to the last agent step (live), or to the decision itself (tabletop), against the target |
| Result | Pass, partial or fail, in one line |

Then `### What happened` (a short timeline), `### Findings` (what didn't work as the runbook says) and `### Follow-ups` (an issue per finding, or "None").

A finding that changes a runbook goes into it by pull request, citing the drill. A drill that fails its target is a finding against the runbook or the system, never a reason to move the target.

Drill records are the evidence for model risk and the auditors (spec Assurance 1), and the release evidence pack carries them.
