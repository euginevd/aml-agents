# 0086. SMR deadlines: a terrorism financing flag and a business-day calendar with public holidays

**Status:** Superseded by [0121](../0121-suspicious-matter-reports.md), 25 December 2026. Accepted 20 December 2026.

Partly supersedes [0084](0084-smr-escalation-by-urgency.md) (point 1's "no new field").

## Context

AUSTRAC gives two SMR deadlines: 24 hours after forming the suspicion if it relates to terrorism financing, and 3 business days after the day the suspicion was formed for any other ([submitting your SMR](https://www.austrac.gov.au/business/core-guidance/reporting/suspicious-matter-reports-smrs/submitting-your-smr), [reporting reform, updated 15 Dec 2025](https://www.austrac.gov.au/amlctf-reform/reforms-guidance/amlctf-program-reform/reporting-austrac-reform)). The AML/CTF Act (s5) defines a business day as "a day other than a Saturday, a Sunday or a public or bank holiday in the place concerned".

Before this record (#55):

- Nothing said an alert was terrorism financing. Decision 0084 inferred the 24-hour clock from a deadline window of 24 hours or less, so a case system that flagged terrorism financing but set 3 business days would be watched on the longer clock.
- The stub case system and the deadline watch counted Monday to Friday and ignored holidays. Raised on Wed 23 Dec 2026, an alert was due on Mon 28 Dec, the NSW additional day for Boxing Day. The legal deadline is the end of Wed 30 Dec. Near a holiday the watch also counted the holiday as time left, so it alarmed up to a day late.
- The 3-business-day deadline ran to the same time of day, not the end of the third business day.

## Decision

1. The case system's `alert.assigned` event carries an optional `terrorism_financing` boolean (default false). Only the case system sets it. No agent output or workflow step has a field for it, as with `deadline_at`.
2. A flagged alert is on the 24-hour clock. The watch uses the earlier of the case system's deadline and 24 hours after `raised_at`, for its own alarm only; it never writes a deadline back. A deadline window of 24 hours or less still reads as urgent (decision 0084), and so does an alert with no `raised_at`.
3. Business days come from one calendar, `aml_shared.business_days`: Monday to Friday, less national and state or territory public holidays and bank holidays. The place concerned is NSW, since the fictional bank is in Sydney; any state or territory can be named. Days are counted on the place's local calendar, so an alert raised at 20:00 UTC counts from the next Sydney day.
4. Holidays come from the open-source `holidays` package, pinned in `uv.lock` (0.110, the latest release at least seven days old). Its NSW dates for 2026 and 2027 match the NSW Government's published list, including the additional Anzac Day Mondays in both years and the first-Monday-in-August bank holiday, and the tests pin those dates.
5. The 3-business-day deadline is the end (23:59:59 local) of the third business day after the local day the suspicion was formed. The 24-hour deadline is 24 clock hours, through weekends and holidays.
6. The stub case system sets deadlines with the same calendar, taking `raised_at` as the moment of suspicion, the conservative reading in the regulatory guide. Four golden alerts (`ovs_escalate_terrorism`) are flagged terrorism financing: transfers to a beneficiary designated for terrorism, due 24 hours after they're raised.

## Rationale

A flag says what the case system knows instead of making the watch guess it from arithmetic, and taking the earlier deadline means a disagreement between the flag and the deadline can only make the alarm come sooner. One calendar for the stub and the watch means the deadline and the warning can't drift apart. A maintained package tracks one-off and changed holidays (NSW added the Anzac Day Mondays for 2026 and 2027 in a 2026 announcement) better than hand-written rules, and pinning it means a change to the calendar shows up in review. It's a library, not a service, so it adds no vendor (AGENTS.md rule 21).

## Implications

- The bank's case system must set `terrorism_financing` when a suspicion relates to terrorism financing, and its deadlines should use the same rules. Its own calendar stays authoritative; this one is the watch's and the stub's.
- Local holiday days that aren't state-wide, such as a regional show day, aren't in the calendar. For a bank in Sydney they don't apply.
- Updating the `holidays` pin can move deadlines. The pinned-date tests in `tests/shared/test_business_days.py` catch a change for 2026 and 2027; later years need the list checked when the pin moves.
- The golden set's pin changed: four of the ten sanctions escalations became terrorism financing escalations, and every 3-business-day deadline moved to the end of its day. Outcomes are unchanged (319 close, 149 lodge, 32 escalate).
- Decision 0084's inference from the deadline window stays as a fallback; its "no new field" choice is superseded by point 1.
