# Buy before build: the agent layer

Two bought products compared with the six agents in this repo, for [draft decision 0102](decisions/0102-build-the-agent-layer.md). The group's principle "buy before build" ([PRI-003](https://github.com/euginevd/reef-architecture/blob/main/principles/pri-003-buy-before-build.md)) asks for it.

This is a desk comparison of the vendors' public pages, read on 24 December 2026. Nobody contacted a vendor or tried a product. "Not stated" means the pages linked here don't say, not that the product can't do it.

## Result

SymphonyAI SRI Agents may fit. Whether to build or buy is open, for the architecture review board to decide. Nasdaq Verafin doesn't fit, going by its pages.

## What a product has to do

1. Cut the time analysts spend gathering evidence.
2. Keep Restricted data under the bank's control: alerts, case notes and suspicious matter reports (SMRs).
3. Work beside the monitoring and case systems the bank already has.
4. Leave every decision to an analyst ([0004](decisions/0004-human-decision.md)).

## Comparison

| | [SymphonyAI SRI Agents](https://www.symphonyai.com/financial-services/sri-agents) | Nasdaq Verafin ([product](https://verafin.com/product/agentic-ai-workforce/), [privacy](https://verafin.com/privacy)) |
| --- | --- | --- |
| What it does | Prepares evidence, risk indicators and a draft narrative before an investigator opens the alert | Triages alerts, and helps with investigations and regulatory reporting |
| Who decides | Investigators keep the conclusions and escalations | People stay involved, but a bank can choose to have alerts cleared automatically |
| Existing case system | Can send its results to it | Can sit over other vendors' systems. Case systems not stated |
| Where it runs | Can be deployed in infrastructure the bank approves | A cloud product |
| Where data is held | Depends on how it's deployed | Not stated |
| Australia | Not stated | Not stated |
| Who holds the encryption keys | Not stated | Not stated |
| Models | Works with model endpoints the bank approves, or the vendor's own | Not stated |
| Audit trail | Traces of each run, and version history | Explained, audit-ready decisions. How they're recorded isn't stated |
| Price | Not stated | Not stated |
| **Fits?** | **May fit** | **No** |

## Why

- **SymphonyAI SRI Agents:** it drafts cases, feeds an existing case system and can run in infrastructure the bank approves. So keeping control of Restricted data doesn't rule it out.
- **Nasdaq Verafin:** it's a cloud product and its pages don't say where data is held, so they don't show that Restricted data would stay under the bank's control.

## Open for the board

- Could SymphonyAI's agents run in the bank's own accounts on the landing zone, in Australia and with bank-held keys? The page doesn't say.
- If they could, what does building still give the bank that buying wouldn't?
- What would each cost to run? The page gives no price.
