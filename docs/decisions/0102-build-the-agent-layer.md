# 0102. Build the agent layer in-house

- **Number:** 0102
- **Owner:** Head of financial crime
- **Status:** Draft
- **Signed by:** Nobody yet. The architecture review board's chair signs it
- **Good until:** A new decision replaces it

Dated 23 December 2026. Applies the group principle "buy before build" ([PRI-003](https://github.com/euginevd/reef-architecture/blob/main/principles/pri-003-buy-before-build.md)) and the bank's principle 3 ([context](../context.md)).

## Context

The group's rule is to buy proven products for common needs. It builds only what sets a company apart or keeps control of Restricted data. A build passes only when a bought product was compared first, and the record says why it was picked or not. No record said this for the agent layer.

Analysts spend most of their time gathering evidence from several systems, not judging it. Alert volumes keep growing, and skilled analysts don't.

## Decision

We build the agent layer in-house. The bought systems stay: transaction monitoring, case management and sanctions screening.

The bank compared bought products first. A market scan and a request for proposal went to vendors before it chose to build. It weighed four options: hire more analysts, tune the monitoring rules, buy a vendor tool, or build agents.

Agents won for three reasons:

1. They cut evidence gathering, the biggest share of each investigation.
2. They keep control of Restricted data. Alerts, case notes and SMRs stay in the bank's own accounts, on the landing zone, with bank-held keys.
3. They keep the bought systems. The agents work beside monitoring and the case system, and analysts keep the tool they know.

So the build meets "buy before build". The comparison came first, and this record says why the bought tools weren't picked. No exception is needed, so there's no end date.

## Consequences

- The team owns the agent layer: its code, evals, releases and running costs.
- The bought monitoring, case and screening systems stay, with their vendors. The agents read from them and never replace them.
- The record stays a draft until the architecture review board's chair signs it.
- If a bought product later does the same job and keeps Restricted data under the bank's control, a new record compares it again.

## Alternatives

- **Hire more analysts:** costs grow with alert volumes, and skilled analysts are hard to find. It doesn't cut the time spent gathering evidence.
- **Tune the monitoring rules:** fewer alerts, but more risk of missing real ones. The evidence gathering per alert stays the same.
- **Buy a vendor tool:** compared through the market scan and the request for proposal. It didn't win. Building keeps control of Restricted data and fits the landing zone, and the agents cut evidence gathering while the bought systems stay.
