# 0100. Fast approvals go to a supervisor

**Status:** Superseded by [0106](../0106-human-decision.md), 25 December 2026. Accepted 22 December 2026.

Extends [0004](0004-human-decision.md) and [0065](0065-monitoring.md).

## Context

The spec's Assurance 5 lists rubber-stamping: approvals faster than a person could review, which trigger a supervisor check. Nothing measured it. After weeks of good drafts an analyst can start accepting them unread, and the only number on the dashboard, agreement, goes up when that happens. The spec doesn't say when the clock starts, how fast is too fast, or what the check does.

## Decision

1. The clock starts when the case system first shows the assigned analyst the package, and stops when they decide. Both times come from the case system, which returns `opened_at` with the decision. Reopening the package doesn't restart it; a newly saved package does. Timing from when the package was saved would make a draft that sat overnight look carefully read.
2. Too fast means faster than reading the draft once: the words in its reasons, its narrative or closure rationale, and the claims it cites, at 240 words a minute, and never under 60 seconds. 240 is about the average adult reading speed, 238 words a minute across 190 studies ([British Psychological Society on Brysbaert, 2019](https://www.bps.org.uk/research-digest/most-comprehensive-review-date-finds-average-persons-reading-speed-slower)). A real review also opens source records, so it takes longer than this. Both are number flags, `review_words_per_minute` and `review_min_seconds`, owned by compliance. **Both figures are proposed, for the owner to confirm.**
3. It covers an approved SMR draft and an accepted closure. A closure waved through is how a suspicion gets missed, so timing only SMRs would leave out the riskier half. Escalations aren't timed, because an investigator looks next. Nor are decisions that go against the agents, or anything in shadow, where the analyst decides before seeing the draft.
4. An acceptance with no usable opening time counts as too fast, because nothing shows the draft was read.
5. The workflow's decision step works this out in plain code (`aml_workflow/review.py`), writes the timing to the audit record, counts `FastApprovals`, and opens a supervisor check in the case system through a new workflow-only tool, `open_supervisor_check`. Cedar forbids it to every agent.
6. The supervisor, never the analyst who decided, reads the alert and the draft and records `sound` or `follow_up` with a note. A follow-up is theirs to take up under the bank's own process.

## Rationale

The check comes after the decision and never holds it. The SMR file is ready the moment the analyst approves, so a flag can't delay a deadline, and the analyst's decision stays the only AML decision (0004). A supervisor who had to clear fast approvals first would be a second approver on a 24-hour clock.

## Alternatives

- Hold a fast approval until a supervisor clears it. Rejected: it puts a queue between the analyst and the deadline.
- Block the button for a minimum time. It teaches people to wait, not read, and hides the signal.
- One fixed time for every draft. Too short for a long SMR narrative, too long for a two-line closure.
- Detect it in the case system. Each bank's would do it differently, and the audit record would have to trust it.

## Implications

- If the check can't be opened, the decision is already on record. The step fails, the `workflow-failures` alarm fires, and a redrive opens it; asking twice gives the same check.
- The new flags and Cedar action change the setup hash, so this is version 0.3.0, with its own criteria to sign. Runs already waiting from an older release have no review limits and aren't timed.
- A bank's case system adapter has to record when the package was first opened, return it as `opened_at`, and give supervisors a queue. The stub has the API but no supervisor screen.
- It catches speed, not attention. Someone who opens a draft, waits and clicks still passes. The supervisor's findings and the override rate cover some of that.
- On-call isn't paged, because this is a conversation between a supervisor and an analyst, not an incident. The count is on the dashboard beside agreement.
