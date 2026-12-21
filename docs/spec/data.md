# Data

Transactions, know your customer (KYC) records, sanctions lists, data classes, lineage, and what the models are allowed to see.

## 1. Alert types

The synthetic alerts mirror a real transaction monitoring queue at an Australian bank. Sanctions name matches are a separate screening queue in real banks, so they aren't an alert type here; the Screening agent still checks sanctions and PEPs on every alert.

| Alert type | What it looks like | Rollout |
| --- | --- | --- |
| Structuring | Cash deposits kept just under the $10,000 threshold, often across branches or days | First: high volume, clear pattern |
| Money mule | An account receiving many unrelated transfers, often scam proceeds, and passing them on fast | Second |
| Rapid pass-through | Money in and straight out again, leaving little balance, with no business reason | Third |
| High-risk overseas transfer | Transfers to higher-risk countries that don't fit the customer's profile | Fourth |

Like a real queue, most generated alerts are false positives: a salaried customer who sold a car, a small business banking its takings. The agents have to get those right too, because closing them quickly is where analysts save the most time.

Each alert carries its customer's business line: retail for individuals and business banking for businesses (wealth exists as a value but the generator makes no wealth customers). The case system sends it on `alert.assigned`, and the `business_lines` flag picks which lines the agents work.

## 2. Systems

The bank systems are listed in the Overview (4.2). In this repo each is a stub: a small API over synthetic data, with the same contract a real system would expose, reached only through AgentCore Gateway.

| Stub | Serves | Tools on top |
| --- | --- | --- |
| Case system | Alerts, notes, drafts, analyst decisions | Read alert, save draft, close alert (analyst approval) |
| Core banking | Accounts and transactions | Transaction query, flow tracing, totals and threshold checks (code) |
| Customer and KYC | Customers, identity, risk rating, expected behaviour, links (directors, joint holders, shared contact details) | Customer lookup, linked-party lookup |
| Screening | Sanctions lists, PEP list, adverse media articles | Name screen, media search |
| Knowledge base | AML program, typology guides, AUSTRAC narrative guidance (fictional bank versions) | Retrieval by the workflow |

## 3. Generator

A seeded, repeatable generator in the repo builds the synthetic bank:

- Customers: individuals and small businesses with realistic jobs, incomes and expected activity; no real names, addresses or numbers.
- Accounts and transactions: months of normal history per customer, so unusual activity stands out against it.
- Typologies: structuring, money mule rings (including the proof case in the Application tab), rapid pass-through and high-risk overseas transfers, planted in a small share of customers.
- False positives: most alerts have an innocent explanation in the data, such as a car sale, a small business banking takings, or a family transfer overseas.
- Attacks: some payment references carry planted instructions, so injection defences are tested on every run.
- Labels: every alert carries its true outcome and the facts a good SMR must contain, which become the golden set in Assurance.
- Fairness groups: each customer is tagged with an age band, customer type, region and country of birth, kept beside the customer records so no stub API serves them, for the fairness split in Assurance 2.1.

The same seed always gives the same bank, so evals are comparable between versions.

## 4. Classes

| Data | Class | Rules |
| --- | --- | --- |
| Customer, KYC and transaction records | Restricted | Stays in Australia; encrypted with bank-held keys; read only by agents |
| Alerts, findings, drafts, SMRs | Restricted, highest sensitivity | Tipping-off risk: visible only to the AML team and the agents on that alert |
| Audit record | Restricted | Seven years, immutable storage |
| Policy and typology guides | Internal | Knowledge base only |
| Synthetic data | Public | Safe for the public repo and the sandbox |

## 5. Minimisation

Each step sees only what it needs:

| Step | Sees | Doesn't see |
| --- | --- | --- |
| Triage | Alert, customer summary | Full history, other customers |
| Diligence | Customer and linked parties | Transactions beyond what the alert names |
| Transactions | Accounts on the alert and accounts the money reaches | KYC documents |
| Screening | Names, dates of birth, countries of parties found | Balances and transactions |
| Drafter | Validated findings | Raw records and payment text |
| Checker | Draft, findings, source values | Anything outside the alert |

## 6. Masking

These never reach a prompt; the tools mask them before returning data:

- Full card and account numbers: last four digits only.
- Tax file numbers, passport and licence numbers: removed; the agent sees only that one is held and verified.
- Full dates of birth: kept only for screening, as a match field, never in narrative. In free text (KYC and case notes, payment references), a full date next to a birth word ("DOB", "born", "date of birth") is removed, and so is the customer's own date of birth in any common format.
- Health or other sensitive notes in case records: removed.

Bedrock Guardrails PII filters catch anything that slips through, on the way in and out, with a profile per agent: Screening may see names and dates of birth, the Drafter names only, and no agent sees identity numbers. Model invocation logs and logs sent to the SIEM pass through the same masking before they're written.

## 7. Lineage

Every finding carries its source (system, record ID, field, value), and every draft sentence links to findings. From any SMR, an auditor can trace each fact back to the record it came from, and see which agent, prompt and model versions handled it.

*Any SMR sentence traces back to the record it came from (Lineage · SMR sentence to source record)*

```mermaid
flowchart LR
  S[SMR sentence] -->|cites| F[Finding id]
  F -->|source| R[System, record id, field, value]
  F --> V[Agent, prompt and model versions]
```
