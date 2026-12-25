# 0090. Drill records

**Status:** Superseded by [0114](../0114-releases.md), 25 December 2026. Accepted 20 December 2026.

## Context

Operations 5 says the kill switch is drilled quarterly and fail-over twice a year, and the production guide lists a kill switch drill as an exit test. Nothing said what a drill should record, where, or how a model risk reviewer or auditor would find it. The tipping-off runbook, the only one that's always severity 1, had no exercise at all.

## Decision

1. `docs/drills/` holds one record per drilled runbook, entries newest first, each with the same fields: date, environment, what was tested, who, time to stop against a target, and result, then what happened, findings and follow-ups.
2. Targets: the kill switch stops every agent step within 5 minutes of the incident lead's word (the flag deploys all at once and the steps see it within about 15 seconds); a suspected tipping off gets the kill switch decision within 15 minutes of the first report.
3. The tipping-off runbook is rehearsed as a tabletop, `docs/runbooks/tabletop-tipping-off.md`, at least yearly and after a change to the Checker, the Drafter or the case system's export. A tabletop touches no system, so it can run before anything is deployed.
4. Each drilled runbook links to its record and the record links back; the docs tests check both, and the format.
5. A drill that misses its target is a finding against the runbook or the system. The target only moves by a new decision record.

## Implications

- The records start as templates: nothing is deployed, so nothing has been drilled. The first live kill switch drill is the production guide's exit test.
- Drill records go into the release evidence pack, so model risk sees them with each release.
- Fail-over drills get a record when the Melbourne runbook is next drilled; this record covers the two the work asked for.
