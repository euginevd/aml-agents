# 0084. SMR deadline escalation follows reporting urgency

**Status:** Superseded by [0121](../0121-suspicious-matter-reports.md), 25 December 2026. Accepted 20 December 2026.

Partly superseded by [0086](0086-smr-deadlines-and-business-days.md): point 1's "no new field" gives way to a `terrorism_financing` flag; the window rule stays as a fallback.

## Context

The deadline watch (decision 0065) alarmed on any undecided alert within one business day of its SMR deadline. AUSTRAC gives two deadlines: 24 hours from forming the suspicion if it relates to terrorism financing, and 3 business days for any other suspicion ([AUSTRAC, reporting reform, updated 15 Dec 2025](https://www.austrac.gov.au/amlctf-reform/reforms-guidance/amlctf-program-reform/reporting-austrac-reform); the same timeframes are in AUSTRAC's [SMR reference guide, December 2025](https://www.austrac.gov.au/sites/default/files/2025-12/AUSTRAC%20Suspicious%20Matter%20Reporting%20-%20Reference%20Guide%20December%202025.pdf)). A 24-hour alert is inside one business day from the moment it's raised, so its only warning came on the first hourly check, with no step up as the deadline neared (#39, #40).

## Decision

1. The watch reads the urgency from the alert's own deadline window, `deadline_at` minus `raised_at`, both from the case system's `alert.assigned` event. A window of 24 hours or less is the 24-hour clock; anything longer is the 3-business-day clock. No new field: the case system already sets the deadline, and the alert types are money laundering typologies.
2. 24-hour clock: escalate once 12 hours or less remain, counted in clock hours, weekends included.
3. 3-business-day clock: escalate once one business day or less remains, as before.
4. Both go to the same `smr-deadline-near` alarm and the analyst's team leader. Each alert in the metric line carries its urgency, hours left and business days left.

## Rationale

Half the 24-hour window leaves the team leader a working day to reassign or decide. Reading the window rather than a new urgency field keeps the event schema stable and can't disagree with the deadline the case system set. An alert with no `raised_at` reads as urgent, so it escalates early, never late.

## Implications

The watch runs hourly, so a 24-hour alert escalates with between 11 and 12 hours left. Setting the 24-hour deadline when a suspicion relates to terrorism financing stays with the bank's case system. Decision 0065's alarm wording is superseded by this record; the rest of 0065 stands.
