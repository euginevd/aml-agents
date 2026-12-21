# AML agents: product vision

*Typically a private repo; shown here as public for sharing purposes, with fictional names, policies and data.*

This is the short, stable statement of what the aml-agents app is for and the rules it must keep. It says what and why. How is in the [specs](spec/), [decision records](decisions/README.md), [runbooks](runbooks/README.md) and [guides](guides/README.md), which all trace back to it.

## Purpose

aml-agents is a production-oriented reference implementation of AI agents that triage anti-money laundering (AML) alerts at a fictional Australian bank. The agents gather the evidence and draft a suspicious matter report (SMR); an analyst makes every decision and lodges every report. It runs on Amazon Bedrock AgentCore in its own AWS accounts, vended by [landing-zones](https://github.com/euginevd/landing-zones), so a bank could take it, prove it in its own environment and run it. It has not been deployed.

*The agents do the legwork; the analyst decides and lodges (System context · bank systems, agents, analyst, AUSTRAC)*

```mermaid
flowchart LR
  TM[Transaction monitoring] -->|raises alert| CS[Case system]
  CS -->|alert.assigned| WF[Workflow and agents]
  WF -->|read only, via Gateway| BS[Core banking, customer and KYC, screening]
  WF -->|draft, evidence, verdict| CS
  CS --> AN((Analyst))
  AN -->|approve, close or escalate| CS
  AN -->|lodges SMR by hand| AU[AUSTRAC Online]
```

The problem:

- Transaction monitoring raises thousands of alerts a day, and most turn out to be false positives.
- Analysts spend most of their time gathering evidence from several systems, not judging it, so real risks wait in the queue while the reporting deadline runs.
- Alert volumes keep growing; skilled analysts don't.
- Missing or late reports are costly. Westpac paid a A$1.3 billion penalty in 2020, and the Commonwealth Bank A$700 million in 2018, for anti-money laundering and counter-terrorism financing (AML/CTF) failures that included late or missing reports.

Why agents:

- High volume and repetitive: every alert needs the same evidence gathered.
- Judgement within each step: structuring, a money mule and a sudden overseas transfer each need different evidence, so agents fit better than fixed rules, while the order of steps stays fixed for audit.
- A clear human decision point: the analyst decides and lodges, so the agents do the legwork without owning the outcome.
- Measurable: time per alert, reports lodged on time, and the share of drafts analysts accept.

Much of the work is code, and stays code. The model only does what code can't: judgement and writing. The analyst keeps the decision.

| Who | Does | Examples |
| --- | --- | --- |
| Code | Anything with a fixed answer | Raising alerts from rules, pulling records, totalling transactions, checking thresholds, matching names against sanctions lists |
| Model | Judgement and writing | Reading payment descriptions, case notes and adverse media; weighing context ("looks like structuring, but he runs a cash business"); writing the SMR narrative |
| Analyst | The decision | Lodge, close or escalate; the agents never do any of these |

The users:

| Who | Role |
| --- | --- |
| AML analyst | Reviews each alert and draft, approves or closes it, and lodges the SMR |
| AML investigator | Takes complex cases the analyst escalates |
| AML/CTF compliance officer | Owns the program, signs off how the agents are used, and answers to AUSTRAC |
| Model risk and internal audit | Validate the agents and check the audit trail |

A worked example is in [Application 11](spec/application.md#11-example-alert).

## Scope

In scope:

- Alert triage, evidence gathering, SMR drafting, the analyst's review, and the audit trail.
- The Terraform that builds the app on what the landing zone vends ([dependencies](spec/dependencies.md)).
- Synthetic customers, transactions and alerts only. Every bank system is a stub behind the same interface a real one would use.

Not in scope:

- Lodging with AUSTRAC, contacting customers, freezing accounts, and onboarding checks. Related cases such as KYC review, sanctions triage and fraud investigation reuse the same pattern later.
- Changes to transaction monitoring rules or thresholds.
- Replacing the case system; analysts keep the tool they know.
- Accounts, network, the permissions boundary and the shared AI services. The landing zone vends them.

## Principles

1. **Analysts decide.** The agents never lodge a report, close an alert or contact a customer on their own.
2. **Code enforces.** A fixed workflow orders the steps; code does anything with a fixed answer, and the model only judgement and writing ([decision 0001](decisions/0001-workflow-pattern.md)).
3. **Maker and checker.** Every draft is checked against the bank's records before an analyst sees it ([decision 0003](decisions/0003-maker-checker.md)).
4. **Least privilege per agent.** Each agent has its own identity and only its own tools.
5. **Built on the landing zone.** Use what it vends, looked up by name, and never rebuild it here.
6. **Nothing fails silently.** Whatever breaks, the alert reaches an analyst, and the deadline clock never waits for the agents.

## Key requirements

### Functional

- Pick up each assigned alert from the case system, and gather evidence from customer, KYC, transaction and sanctions data.
- Draft the SMR in a simplified fictional format modelled on AUSTRAC's SMR fields (schemas/smr.v1), citing every transaction it relies on.
- Check every amount and date in a draft against the core banking record before an analyst sees it.
- Show the analyst the draft, the evidence and the agents' reasoning inside the existing case system.
- Close an alert or mark a report ready only after the analyst approves.
- Produce the SMR file for the analyst to upload to AUSTRAC Online.

### Non-functional

| Area | Requirement |
| --- | --- |
| Speed | Evidence and draft ready within 15 minutes of an alert |
| Availability | Important tier: back within four hours, with manual work as the fallback |
| Data | Restricted class; customer data and model calls stay in Australia |
| Records | The audit record (every step, tool call, model call and decision, masked) kept seven years; raw traces 90 days |
| Traceability | One trace ID from alert to decision |
| Cost | Hard token cap per alert, cost per alert reported, and a monthly budget |
| Security | Own identity per agent, least privilege, no long-lived keys |

## Constraints

- SMR: a bank must report to the Australian Transaction Reports and Analysis Centre (AUSTRAC) when it suspects money laundering, terrorism financing, tax evasion or other crime, under the AML/CTF Act 2006.
- Timing: within three business days of forming the suspicion, or 24 hours for terrorism financing.
- Tipping off: nothing may be disclosed that could prejudice an investigation, including that a report is being made; the offence was reframed by the AML/CTF Amendment Act 2024, in force from 31 March 2026.
- Records: transaction and identification records kept for seven years.
- Lodging: through AUSTRAC Online; with no submission API yet, it stays a human step.
- Also in play: APRA CPS 234 (notify within 72 hours of a material incident, and within 10 business days of a material control weakness), APRA CPS 230 (critical operations, tolerance levels for maximum disruption, and material service providers such as AWS), and the Privacy Act 1988.
- A public reference: fictional names, IDs and data only.

## Success measures

Pilot targets, measured against today's manual process for the same alert type.

| Measure | Today | Target |
| --- | --- | --- |
| Analyst time per alert | About 45 minutes | Under 15 minutes |
| SMRs lodged within three business days | Most | Every one |
| Drafts accepted without major edits | Not applicable | 80% or more |
| Time to close a false positive | Days | Same day |
| Actions taken without an analyst's approval | Not applicable | None, ever |
| Tipping-off or data leak incidents | None | None |

## How this changes

| | |
| --- | --- |
| Owner | AML/CTF compliance (the repo owner here; `@bank/aml-compliance` in a bank) |
| Who proposes | Anyone, through an issue labelled Intent |
| Who approves | The owner only, enforced by CODEOWNERS on this file |
| Change class | Intent ([AGENTS.md](../AGENTS.md) section 2) |
| Agents | Never edit it without the owner's approval in that issue |
| Review | Yearly, or when a regulation, model or AWS service changes |

This file changes rarely. Detail that changes more often lives elsewhere:

| Moved to | What |
| --- | --- |
| [Application 11](spec/application.md#11-example-alert) | A worked example, from alert to decision |
| [Dependencies](spec/dependencies.md) | What the landing zone vends and the bank systems the agents read |
| [Roadmap](roadmap.md) | Rollout stages and gates, and the build order |
| [Glossary](glossary.md) | AML and agent terms |
