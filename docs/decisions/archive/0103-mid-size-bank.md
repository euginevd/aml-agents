# 0103. A mid-size bank inside the group

**Status:** Superseded by [0122](../0122-rollout.md), 25 December 2026. Accepted 24 December 2026.

Changes the size behind [0095](0095-retail-pilot-with-haiku-closures.md).

Prod's budget is now A$10,000 a month, not US$10,000 ([0104](0104-prod-budget.md)).

## Context

These docs described a bank with about 8 million customers, 30,000 staff, 700 branches and A$600 billion in assets, listed on the stock exchange. The group’s own docs have Reef Bank at about 2 million customers and A$100 billion, owned by Reef Financial Group ([Context 1](https://github.com/euginevd/reef-architecture/blob/main/docs/context.md#1-group)).

## Decision

1. Reef Bank is a mid-size bank: about 2 million customers, 4,000 staff, 150 branches and A$100 billion in assets.
2. Reef Financial Group owns all its shares, so it isn’t listed itself.
3. Full volume is about 500 alerts a day, in place of 2,000.
4. The pilot stays at about 300 alerts a day, retail only.

## Implications

- At A$1 to A$2 an alert, full volume costs about A$15,000 to A$30,000 a month. That can still pass the prod budget of US$10,000, so the pilot in 0095 stands.
- The pilot covers a bigger share of the alerts than before. Scaled down the same way as the bank, it would be about 75 a day.
- No agent, prompt, flag, budget or test changes.
