# 0102. Build the agent layer in-house

- **Number:** 0102
- **Owner:** Head of financial crime
- **Status:** Draft
- **Signed by:** Nobody yet. The architecture review board's chair signs it
- **Good until:** Open. The board sets an end date if it finds the build is an exception

Dated 23 December 2026. Applies the group principle "buy before build" ([PRI-003](https://github.com/euginevd/reef-architecture/blob/main/principles/pri-003-buy-first.md)) and the bank's principle 3 ([context](../context.md)).

## Context

The group's rule is to buy proven products for common needs. It builds only what sets a company apart or keeps control of Restricted data. A build passes only when a bought product was compared first, and the record says why it was picked or not. No record said this for the agent layer.

Analysts spend most of their time gathering evidence from several systems, not judging it. Alert volumes keep growing, and skilled analysts don't.

## Decision

We propose to build the agent layer in-house. The bought systems stay: transaction monitoring, case management and sanctions screening.

**Open for the board:** whether to build or to buy SymphonyAI SRI Agents, and so whether the build meets "buy before build". This draft doesn't settle either.

## Rationale

There are four options: hire more analysts, tune the monitoring rules, buy a vendor tool, or build agents. The case for building agents has three parts:

1. They cut evidence gathering, the biggest share of each investigation.
2. They keep control of Restricted data. Alerts, case notes and SMRs stay in the bank's own accounts, on the landing zone, with bank-held keys.
3. They keep the bought systems. The agents work beside monitoring and the case system, and analysts keep the tool they know.

## Alternatives

Two bought products are compared in a [desk comparison](../buy-before-build.md) of their public pages, read on 24 December 2026:

- **SymphonyAI SRI Agents may fit.** It drafts cases, feeds existing case systems and can be deployed in infrastructure the bank approves. So keeping control of Restricted data doesn't rule it out.
- **Nasdaq Verafin doesn't fit.** It's a cloud product, and its pages don't say where data is held.

- **Hire more analysts:** costs grow with alert volumes, and skilled analysts are hard to find. It doesn't cut the time spent gathering evidence.
- **Tune the monitoring rules:** fewer alerts, but more risk of missing real ones. The evidence gathering per alert stays the same.
- **Buy a vendor tool:** still open. SymphonyAI SRI Agents may fit, and Nasdaq Verafin doesn't ([comparison](../buy-before-build.md)).

## Implications

- The team owns the agent layer: its code, evals, releases and running costs.
- The bought monitoring, case and screening systems stay, with their vendors. The agents read from them and never replace them.
- The record stays a draft until the architecture review board's chair signs it.
- If the board chooses to buy, a new record replaces this one.
- If another bought product later does the same job and keeps Restricted data under the bank's control, a new record compares it again.
