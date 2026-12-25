# 0104. Prod's budget is in Australian dollars

**Status:** Superseded by [0120](../0120-monitoring-and-cost.md), 25 December 2026. Accepted 24 December 2026.

Changes the prod budget in [0094](0094-business-lines-and-haiku-closures-flags.md), [0095](0095-retail-pilot-with-haiku-closures.md), [0098](0098-tripwires.md) and [0103](0103-mid-size-bank.md).

## Context

These docs gave prod US$10,000 a month. Its request in landing-zones asks for A$10,000 ([amla.yaml](https://github.com/euginevd/landing-zones/blob/main/requests/teams/amla.yaml)), and that request sets the account's real budget.

## Decision

1. Prod's budget is A$10,000 a month, the same as the request. Dev and test stay at US$2,000 each, which the request already matches.
2. The pilot stays as it is: retail banking only, about 300 alerts a day.

## Implications

- **The pilot may not fit.** Over a 30-day month, 300 alerts a day cost about A$9,000 to A$18,000 in models, at the estimated A$1 to A$2 an alert. A$10,000 covers it only if an alert costs about A$1.11 or less, before the smaller platform charges.
- At the A$1.50 an alert that 0095 allows, the pilot costs about A$13,500 a month, and A$10,000 pays for about 220 alerts a day.
- The estimate isn't confirmed yet. The shadow stage measures the real cost per alert, so the pilot or the budget gets settled then.
- The cost tripwire still uses US$10,000, about A$15,500 at its exchange rate, so its monthly alarm goes off too late for this budget. The limit is in the setup hash, so changing it needs a new release version with its own acceptance criteria and sign-offs. Until then, the budget alerts the landing zone sets at 80% and 100% of A$10,000 cover it.
