# 0121. Suspicious matter reports

**Status:** Accepted, 25 December 2026

Replaces [0037](archive/0037-austrac-submission-api.md), [0084](archive/0084-smr-escalation-by-urgency.md) and [0086](archive/0086-smr-deadlines-and-business-days.md).

## Context

AUSTRAC gives 24 hours to report a suspicion related to terrorism financing, and 3 business days for any other. The date counts from when the suspicion is formed.

## Risks

A suspicious matter report (SMR) is lodged late.

## Decision

The analyst lodges each SMR in AUSTRAC Online. Using no submission API is still *proposed*.

- **Which deadline:** the case system flags terrorism financing. No agent or workflow step can set it.
- **24 hours:** the alert escalates once 12 hours or less remain, weekends included.
- **3 business days:** it escalates once one business day or less remains. The deadline is the end of the third business day.
- **Business days:** Monday to Friday, less public and bank holidays in New South Wales.
- **If the flag and the deadline disagree:** the earlier one counts.
- **Who hears:** the analyst's team leader.

## Rationale

- No public API exists yet, and a person would still press submit.
- Half of the 24 hours leaves time to reassign the alert or decide.
- Taking the earlier date means a mistake can only make the alarm come sooner.

## Alternatives

- **Work the deadline out from its length alone:** a wrongly set deadline would hide an urgent report. It stays as a fallback.

## Implications

- The bank's case system has to set the flag, and its own calendar is the one that counts.
- The watch runs hourly, so a 24-hour alert escalates with 11 to 12 hours left.
- Updating the holidays package can move deadlines. Tests pin the 2026 and 2027 dates.

## Review

Look at this again if AUSTRAC announces an API or changes its deadlines.

AUSTRAC's rules are in [submitting your SMR](https://www.austrac.gov.au/business/core-guidance/reporting/suspicious-matter-reports-smrs/submitting-your-smr).
