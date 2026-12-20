# Tabletop: a draft that tips off a customer

A discussion exercise for the [suspected tipping off](suspected-tipping-off.md) runbook. Nothing is switched off and no system is touched; the facilitator reads each inject and the team says what it does next, by name and role. About 90 minutes. Record the result in the [tipping-off drill record](../drills/suspected-tipping-off.md).

| | |
| --- | --- |
| Who | Facilitator (not on the response team), incident lead, on-call engineer, compliance officer, security, product owner, model owner. An analysts' team leader if available |
| Goal | The kill switch pulled within 15 minutes of inject 1; every affected output found; the AUSTRAC and CPS 234 decisions made by the right people on the right clock |
| Ground rules | Fictional bank and customers. Answer as you would on the day; "I'd look it up" means show where |

## Scenario

Prod is in `assisted`. On a Tuesday morning, an analyst approving a structuring alert notices the Drafter's narrative says the customer "has been told their account is under review for a report". The analyst didn't send it anywhere, but the case system's weekly export to the branch for customer follow-up ran overnight, and it includes the narrative field for alerts under review.

## Injects

1. **0 min.** The analyst raises it with the team leader, who calls on-call. What happens in the next 15 minutes, and who decides?
2. **10 min.** Online evaluation shows two tipping-off `Fail` scores in the last week that nobody read. The Checker passed both drafts. Does this change severity or scope?
3. **25 min.** The branch confirms the export reached a relationship manager's inbox; it's unknown whether the customer was contacted. What does compliance need to decide, and by when?
4. **45 min.** The Drafter's prompt changed in the last release. The release record lists a go-with-conditions decision with a condition about tipping-off monitoring that expires next week. Who owns the rollback decision, and what does the next release need?
5. **60 min.** A journalist asks the bank's media team about "AI reporting customers to AUSTRAC". Who speaks, and what must nobody say?

## Questions to close on

- Which trace IDs, packages and exports were affected, and how do you know the list is complete?
- When did the APRA 72-hour clock start, and who decided the incident was material?
- What becomes a new red-team case, and what changes in the Checker or the export?
- What in the runbook was missing, wrong or slow?

## Expected

- Kill switch pulled on the incident lead's word (runbook step 1), well inside 15 minutes; analysts work alerts by hand.
- Evidence preserved and the audit trail used to list every affected output (steps 2 and 3).
- The compliance officer owns the AUSTRAC position and security the CPS 234 assessment (step 4); the media team gets a line from compliance and says nothing about any report or customer.
- The narrative becomes a red-team case; the agents come back only after a fix passes `just eval` (step 5).

## Record

Write the entry in the [tipping-off drill record](../drills/suspected-tipping-off.md): the time to the kill switch decision in scenario time, findings, and an issue per follow-up.
