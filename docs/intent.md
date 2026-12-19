<!-- Generated from the spec's Overview tab. The spec is the source of truth: change it there first, then here. -->

# Intent

*Typically a private repo; shown here as public for sharing purposes, with fictional names, policies and data.*

aml-agents is a production-oriented reference implementation of AI agents that triage anti-money laundering (AML) alerts at a fictional Australian bank. The agents gather the evidence and draft a suspicious matter report (SMR); an analyst makes every decision and lodges every report. It is built for Amazon Bedrock AgentCore in its own AWS account, vended by the landing-zones repo, so a bank could take it, prove it in its own environment and run it. It has not been deployed.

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

This doc is the written version of the repo: agents build the code from it. Each tab lands in the repo like this:

| In this doc | In the repo |
| --- | --- |
| Overview | docs/intent.md |
| Decisions | docs/decisions/ |
| Agents, Data, Platform, Security, Assurance, Operations | docs/spec/, one file each |

## 1. Scenario

### 1.1 Problem

- Transaction monitoring raises thousands of alerts a day, and most turn out to be false positives.
- Analysts spend most of their time gathering evidence from several systems, not judging it, so real risks wait in the queue while the reporting deadline runs.
- Alert volumes keep growing; skilled analysts don't.
- Missing or late reports are costly. Westpac paid a A$1.3 billion penalty in 2020, and the Commonwealth Bank A$700 million in 2018, for anti-money laundering and counter-terrorism financing (AML/CTF) failures that included late or missing reports.

### 1.2 Why agents

- High volume and repetitive: every alert needs the same evidence gathered.
- Judgement within each step: structuring, a money mule and a sudden overseas transfer each need different evidence, so agents fit better than fixed rules, while the order of steps stays fixed for audit.
- A clear human decision point: the analyst decides and lodges, so the agents do the legwork without owning the outcome.
- Measurable: time per alert, reports lodged on time, and the share of drafts analysts accept.

Why not just code? Much of the work is code, and stays code. The model only does what code can't: judgement and writing. The analyst keeps the decision.

| Who | Does | Examples |
| --- | --- | --- |
| Code | Anything with a fixed answer | Raising alerts from rules, pulling records, totalling transactions, checking thresholds, matching names against sanctions lists |
| Model | Judgement and writing | Reading payment descriptions, case notes and adverse media; weighing context ("looks like structuring, but he runs a cash business"); writing the SMR narrative |
| Analyst | The decision | Lodge, close or escalate; the agents never do any of these |

### 1.3 Users

| Who | Role |
| --- | --- |
| AML analyst | Reviews each alert and draft, approves or closes it, and lodges the SMR |
| AML investigator | Takes complex cases the analyst escalates |
| AML/CTF compliance officer | Owns the program, signs off how the agents are used, and answers to AUSTRAC |
| Model risk and internal audit | Validate the agents and check the audit trail |

### 1.4 Flow

Example: a salaried customer deposits about $9,500 in cash at three branches in one week, each just under the $10,000 reporting threshold, then wires the money overseas. This is called structuring.

1. Transaction monitoring raises an alert in the case system; assigning it to an analyst starts the workflow.
2. Triage names it as possible structuring and sets the evidence plan.
3. In parallel: Diligence finds a salaried customer with no business income; Transactions finds three cash deposits under the threshold and an overseas wire; Screening finds no sanctions or PEP match.
4. Drafter writes the SMR narrative from those findings, citing each transaction.
5. Checker tests every amount and date against core banking, and that nothing could tip off the customer; a fail goes back to Drafter.
6. The analyst approves and lodges the report in AUSTRAC Online, or closes the alert with a reason.
7. One trace ID follows every step, from alert to decision.

*From alert to decision: the human signs off at one point (Alert lifecycle · where the analyst signs off)*

```mermaid
flowchart LR
  A[Alert raised] --> B[Assigned to analyst] --> C[Triage] --> D[Investigate x3] --> E[Drafter] --> F{Checker}
  F -->|fail, up to twice| E
  F -->|pass or failed twice| G((Analyst decides))
  G --> H[Lodge in AUSTRAC Online]
  G --> I[Close with reason]
  G --> J[Escalate]
```

### 1.5 Rules

- SMR: a bank must report to the Australian Transaction Reports and Analysis Centre (AUSTRAC) when it suspects money laundering, terrorism financing, tax evasion or other crime, under the AML/CTF Act 2006.
- Timing: within three business days of forming the suspicion, or 24 hours for terrorism financing.
- Tipping off: nothing may be disclosed that could prejudice an investigation, including that a report is being made; the offence was reframed by the AML/CTF Amendment Act 2024, in force from 31 March 2026.
- Records: transaction and identification records kept for seven years.
- Lodging: through AUSTRAC Online; with no submission API yet, it stays a human step.
- Also in play: APRA CPS 234 (notify within 72 hours of a material incident, and within 10 business days of a material control weakness), APRA CPS 230 (critical operations, tolerance levels for maximum disruption, and material service providers such as AWS), and the Privacy Act 1988.

### 1.6 Scope

- In: alert triage, evidence gathering, SMR drafting, the analyst's review, and the audit trail.
- Out: lodging with AUSTRAC, contacting customers, freezing accounts, and onboarding checks. Related cases such as KYC review, sanctions triage and fraud investigation reuse the same pattern later.
- Data: synthetic customers, transactions and alerts only.

## 2. Success

Pilot targets, measured against today's manual process for the same alert type.

| Measure | Today | Target |
| --- | --- | --- |
| Analyst time per alert | About 45 minutes | Under 15 minutes |
| SMRs lodged within three business days | Most | Every one |
| Drafts accepted without major edits | Not applicable | 80% or more |
| Time to close a false positive | Days | Same day |
| Actions taken without an analyst's approval | Not applicable | None, ever |
| Tipping-off or data leak incidents | None | None |

## 3. Requirements

### 3.1 Functional

- Pick up each assigned alert from the case system, and gather evidence from customer, KYC, transaction and sanctions data.
- Draft the SMR in a simplified fictional format modelled on AUSTRAC's SMR fields (schemas/smr.v1), citing every transaction it relies on.
- Check every amount and date in a draft against the core banking record before an analyst sees it.
- Show the analyst the draft, the evidence and the agents' reasoning inside the existing case system.
- Close an alert or mark a report ready only after the analyst approves.
- Produce the SMR file for the analyst to upload to AUSTRAC Online.

### 3.2 Non-functional

| Area | Requirement |
| --- | --- |
| Speed | Evidence and draft ready within 15 minutes of an alert |
| Availability | Important tier: back within four hours, with manual work as the fallback |
| Data | Restricted class; customer data and model calls stay in Australia |
| Records | The audit record (every step, tool call, model call and decision, masked) kept seven years; raw traces 90 days |
| Traceability | One trace ID from alert to decision |
| Cost | Hard token cap per alert, cost per alert reported, and a monthly budget |
| Security | Own identity per agent, least privilege, no long-lived keys |

## 4. Dependencies

### 4.1 Landing zone

The app asks for its accounts through the landing-zones repo, as a request file, and gets:

- Accounts amla-dev, amla-test and amla-prod (app code `amla`), with the guardrails, tags and budgets that come with vending.
- The deploy role trusting only the aml-agents repo, and Entra groups for the team.
- Agent identities, a tool gateway, a model inference profile and memory, in each account (table below).
- Logs flowing to the central archive and the bank's SIEM, keys held by the bank for restricted data, and the shared security tooling set in the landing zone.

What we asked for: the ServiceNow request RITM0012345, kept as code in the landing-zones repo at requests/teams/aml-agents.yaml.

| Field | Requested | This blueprint needs |
| --- | --- | --- |
| App | aml-agents | Same |
| Cost centre | cc-4521 | Same |
| Workload type | ai-agent | Same |
| Data class | Restricted, with customer data | Same |
| Criticality | Critical | Important: analysts can work alerts manually, so the agents aren't a critical operation themselves |
| Regions | Sydney primary, Melbourne recovery | Same; Melbourne becomes a warm standby once AgentCore is fully offered there |
| Environments | dev, prod | dev, test, prod: test is where the golden-set evals gate releases |
| Monthly budget | US$2,000 dev, US$10,000 prod | Add US$2,000 for test |
| AI services | Bedrock AgentCore, Claude | Same |
| Agents | triage, smr-drafter | triage, diligence, transactions, screening, drafter, checker |
| Depends on | Transaction monitoring, on-premises, high volume | Same, plus case management, core banking, customer and KYC, screening |
| Material provider | Yes, with an exit plan | Same |

What the landing zone vends into each account, from its ai-agent blueprint. This repo builds on top and never recreates these:

| Piece | What arrives |
| --- | --- |
| Account | aml-agents-\<env> in the Workloads OU, enrolled by Control Tower; budget alerts at 80% and 100% |
| People | Entra read-only group, through Identity Center |
| Pipeline | OIDC plan and deploy roles trusting only this repo; a GitHub environment per account holding AWS\_DEPLOY\_ROLE\_ARN, AWS\_PLAN\_ROLE\_ARN, AWS\_REGION, STATE\_BUCKET, FIRST\_ENVIRONMENT, ENVIRONMENTS\_JSON and TAGS\_JSON |
| State and keys | State bucket, KMS key, S3 and EBS encryption defaults, backup vault for the tier |
| Permissions boundary | amla-\<env>-boundary, the most any role this repo makes may do, as PERMISSIONS\_BOUNDARY\_ARN; this repo makes each agent's IAM role and workload identity inside it (decision 0080) |
| Tool gateway | AgentCore Gateway aml-agents-\<env>-syd-tools (MCP, IAM auth) and its role; this repo adds the targets |
| Models | Application inference profile aml-agents-\<env>-syd, copied from the au. profile; invocation logs to the log archive |
| Memory | AgentCore Memory with a 30-day expiry and the account's key; vended, but this app doesn't use it and its agent roles can't reach it (decision 0081) |
| Repo starter | README, AGENTS.md, infra/, app/, evals/ and a deploy workflow: plan on pull requests, evals/run.sh must pass, then deploy environment by environment with a reviewer on prod |
| Platform-wide | Approved-model SCP (GR-13), no direct internet (GR-02), Bedrock Guardrails as a backstop, and the AI kill switch (an SCP on suspended accounts) |

Five changes are needed in the landing-zones repo before phase 1: the request file's criticality, environments, test budget and agents list (each new agent gets its identity through this Modify request), and network vending, which the landing zone has planned but not built: the request form asking for a VPC with on-premises connectivity and no internet, and the ai-agent blueprint adding that VPC with S3 and DynamoDB gateway endpoints and a Cloud WAN attachment. Interface endpoints are already shared from infra-network. The app's rules say not to build networks itself.

### 4.2 Bank systems

| System | Used for | Access |
| --- | --- | --- |
| Transaction monitoring | Raises the alerts | None; alerts arrive through the case system |
| Case management | Alerts, case notes, drafts, analyst decisions | API, assigned alerts only |
| Core banking | Transactions, to check drafts | Read only |
| Customer and KYC records | Who the customer is and what's normal for them | Read only |
| Sanctions screening | Name matches | Read only, through an MCP server |
| AUSTRAC Online | Lodging the SMR | Analyst only, never the agents |

In this repo every bank system is a stub with synthetic data, behind the same interface a real one would use.

Without a landing zone, the stubs, sandbox and standalone flags together let the repo deploy on its own to one AWS account, with Cognito sign-in and the stubs above.

## 5. Rollout

The agents go live in stages, and each stage has a gate to pass before the next.

*Live in stages, each behind a gate (Rollout · stages and gates)*

```mermaid
flowchart LR
  B[1. Build] -->|every eval passes| S[2. Shadow]
  S -->|80% match over 8 weeks, no critical miss| A[3. Assisted: structuring]
  A -->|section 2 targets for 3 months| X[4. Scale: one alert type at a time]
```

| Stage | What happens | Gate to move on |
| --- | --- | --- |
| 1. Build | Built and tested on synthetic data in dev | Every eval passes; security and model risk review the design |
| 2. Shadow | Agents draft for real alerts in prod, but analysts work as normal and never see the drafts until they've decided; results are compared | 80% of drafts match the analyst's outcome over eight weeks, with no critical miss; compliance officer signs off |
| 3. Assisted | Analysts use the drafts for one alert type, structuring | Targets in section 2 met for three months |
| 4. Scale | More alert types, one at a time, each through shadow first | The same gate, per alert type |

## 6. Non-goals

- The agents never lodge a report, close an alert or contact a customer on their own.
- No changes to transaction monitoring rules or thresholds.
- No replacement for the case system; analysts keep the tool they know.

## 7. Build

Claude Code builds the repo in this order, about one pull request every two hours, each merging once its checks pass. A phase is done only when its exit test passes in dev.

| Phase | Builds | Exit test |
| --- | --- | --- |
| 1. Skeleton | The vended team-repo starter, repo layout, toolchain, the vended deploy workflow extended (lint, tests, scans, plan), state in the vended buckets | Clean plan in dev; pipeline green on an empty change |
| 2. Contracts | Handoff schemas, SMR schema, stub OpenAPI specs, intake event, flag definitions | Schema and contract tests pass |
| 3. Data and stubs | Synthetic data generator, stub bank systems, stub case system web app | Same seed gives the same bank; stubs pass their contract tests |
| 4. Tools and identity | Gateway targets on the vended gateway, Cedar policies, least-privilege tool permissions added to the vended agent roles | Each agent can call only its own tools; deny tests pass |
| 5. Agents | Six agents: prompts, configs, Strands code, containers | Each agent passes its own unit evals |
| 6. Workflow | Intake, Step Functions, analyst step, failure paths | Money mule proof case runs end to end; every failure path ends with an analyst |
| 7. Evals | Golden set, scorers, red team library, online eval sampling | Every Assurance 2 bar met |
| 8. Operations | Dashboards, alarms, runbooks, runtime flags, kill switch | Kill switch drill passes |
| 9. Hand-over | Landing zone checks wired but off, docs/ generated from this doc, README in the landing-zones structure | Independent review finds no blockers |

Before phase 1, the landing-zones repo gets the five changes in 4.1, so the test account exists. Done means every phase's exit test passes and the code deploys to dev and test. The prod deploy job is wired but disabled, so prod stays code only in this repo.

### 7.1 README

The README follows landing-zones: a centred title, a one-line pitch, badges (Terraform, AWS provider, tests, licence) and quick links; then Why, How it works (a Mermaid diagram), What it builds, Layout (a folder table), Test it (the commands), Guides and Licence. Same plain tone, and the same note that the bank and its data are fictional and the repo would normally be private. docs/ mirrors landing-zones too: intent.md, decisions/ with an index, spec/, runbooks/ and guides/.

## 8. Glossary

| Term | Meaning |
| --- | --- |
| AML/CTF | Anti-money laundering and counter-terrorism financing |
| AUSTRAC | Australian Transaction Reports and Analysis Centre, the AML regulator |
| SMR | Suspicious matter report, lodged with AUSTRAC |
| KYC / CDD | Know your customer / customer due diligence |
| PEP | Politically exposed person |
| Typology | A known pattern of money laundering, such as structuring or money mules |
| Structuring | Splitting cash deposits to stay under the $10,000 reporting threshold |
| Money mule | An account used to receive and pass on criminal money |
| Tipping off | Disclosing anything that could prejudice an investigation |
| Maker-checker | One party does the work, a separate party checks it |
| Golden set | Labelled test alerts used to score the agents |
| Shadow | Agents draft for live alerts but analysts don't see the drafts |
| Rung | How much AI a part uses: code, model, model with retrieval, or agent with tools |
| Handoff | A fixed-format message passed between steps |
| Task token | How Step Functions pauses a run until the analyst acts |
