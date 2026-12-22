# Application

Which agents there are, how they're orchestrated, the tools each can use, and where a human signs off.

## 1. Pattern

A fixed workflow with six specialist agents inside it, and an analyst at the end. The workflow is the orchestrator: every alert takes the same path, so model risk and auditors can see what happened and why, while each agent uses judgement inside its own step.

1. Triage reads the alert and sets the evidence plan.
2. Diligence, Transactions and Screening run in parallel, in up to three rounds: leads found in one round (a linked party, an account the money reached) go to all three in the next.
3. Drafter writes the SMR narrative from their findings.
4. Checker reviews the draft; a fail goes back to Drafter, at most twice, then on to the analyst marked as failed.
5. The workflow stops at the analyst, who approves and lodges, or closes the alert with a reason.

*Every alert takes the same path, ending with a person (Workflow · six agents, one parallel step, the maker-checker loop)*

```mermaid
flowchart TD
  I[alert.assigned] --> T[Triage]
  T --> P{{Parallel, up to 3 rounds}}
  P --> D[Diligence]
  P --> X[Transactions]
  P --> S[Screening]
  D & X & S --> L{New leads and rounds left?}
  L -->|yes| P
  L -->|no| R[Drafter]
  R --> C[Checker]
  C -->|fail, at most twice| R
  C -->|pass, or failed twice| AN((Analyst))
```

Only the three investigators loop through tools; the rest are single model calls, and nothing happens without the analyst.

## 2. Agents

| Agent | Bank term | Job | Reads | Writes | Never |
| --- | --- | --- | --- | --- | --- |
| Triage | Alert triage | Names the typology (structuring, money mule, rapid pass-through, high-risk overseas transfer), gives a first read (likely\_false\_positive or needs\_review) and sets the evidence plan | Alert, customer summary | Typology, assessment and plan | Closes an alert or skips a step |
| Diligence | Customer due diligence (CDD) | KYC record, risk rating, expected behaviour, related parties | Customer and KYC records, read only | CDD findings | Sees customers outside the alert |
| Transactions | Transaction analysis | Patterns, counterparties and money flows against the customer's profile; deterministic tools do the maths | Core banking transactions, read only | Analysis findings | Changes or moves money |
| Screening | Sanctions and PEP screening | Sanctions, politically exposed persons (PEPs) and adverse media | Screening services, read only | Screening findings | Calls the web directly |
| Drafter | SMR drafting | Recommends lodge, close or escalate, then writes the SMR narrative or, for a close, a closure rationale, citing the evidence. On Haiku when haiku\_closures is on and Triage read the alert as a likely false positive (decision 0095) | Validated findings only | Draft SMR | Sees raw payment text or calls the case system |
| Checker | Quality assurance (QA) | The checker in maker-checker: every fact against source, completeness, tipping-off risk | Draft, findings, source records | Pass or fail, with reasons | Edits the draft itself |

No agent can call another directly; only the workflow passes work between them.

## 3. Rungs

Each part sits on the lowest rung that does the job: code, then a model call, then a model call with retrieval, then an agent with tools. Climbing a rung adds cost and risk, so each one has to be earned.

| Part | Rung | Why this rung, and not lower |
| --- | --- | --- |
| Alert raising, maths, fact matching | Code | Fixed answers; transaction monitoring rules, totals, thresholds, name matching and amount-and-date checks are all deterministic |
| Triage | Model + retrieval | Naming the typology is judgement over the alert and the bank's typology guides; the workflow hands it the alert, so it needs no tools |
| Diligence | Agent + tools | What to look up next depends on what it finds: a director, a joint holder, a linked account |
| Transactions | Agent + tools | Follows the money hop by hop; which accounts to pull depends on the last result; maths runs as code tools |
| Screening | Agent + tools | Each new party found needs screening, and adverse media needs reading and weighing, not just matching |
| Drafter | Model + retrieval | Writing is judgement and words; it gets the schema-validated findings handed in, plus the bank's AML program and AUSTRAC narrative guidance retrieved for it |
| Checker | Code + model | Code matches every amount and date against source; the model judges completeness and tipping-off risk |
| Decision | Analyst | Lodge, close or escalate stays with a person |

Strictly, three of the six are agents: an LLM in a harness, looping through tool calls until its plan is covered, bounded by a step limit, a token cap and its own tool list. Triage, Drafter and Checker are single model calls inside the workflow. The system is called agents for short; the doc and the code keep the difference.

### 3.1 Proof case

A money mule alert that code alone can't work, used in the evals and the demo:

1. The alert: a student account receives 14 transfers from unrelated people in two days and sends most of it on.
2. Transactions follows the money out and finds it went to three accounts, opened within the last month.
3. Diligence looks those three up and finds they share a phone number and address with a fourth customer, who isn't on the alert.
4. Transactions pulls that fourth account and finds it sends overseas to a crypto exchange.
5. Screening checks the new parties and finds adverse media on the fourth customer, linked to a scam ring.

*Each answer decides the next lookup, and the ring surfaces (Proof case · the money mule ring, hop by hop)*

```mermaid
flowchart LR
  S[Student account: 14 inbound transfers in 2 days] -->|Transactions| A1[New account 1]
  S --> A2[New account 2]
  S --> A3[New account 3]
  A1 & A2 & A3 -->|Diligence: shared phone and address| F[Fourth customer, not on the alert]
  F -->|Transactions| C[Overseas crypto exchange]
  F -->|Screening| M[Adverse media: scam ring]
```

None of steps 2 to 5 could be planned upfront: each lookup depends on the last answer. A fixed script would either pull every possible account in advance, which is slow and breaks data minimisation, or stop at the first hop and miss the ring. That's why the three investigators are agents with tools, and the rest of the system isn't.

## 4. Anatomy

Each agent is four things, all in the repo under app/agents/\<name>/ (code in src/, tools defined in app/tools/, policies in policies/):

| Part | What it is | File |
| --- | --- | --- |
| Prompt | The agent's profile: role, steps, output format, what it must never do | prompt.md |
| Config | Pinned model and version, settings, allowed tools, limits | agent.yaml |
| Tools | The MCP tools it may call, defined in the Gateway; maths runs as plain code | tools/ |
| Code | Python with the Strands Agents SDK, packaged as a container for AgentCore Runtime | app/ |

## 5. Versioning

The repo is the master copy. A change to any part, prompt included, is a pull request.

1. The pull request runs the agent against the golden alert set; scores must hold.
2. The owner approves; a model change also needs model risk sign-off.
3. The pipeline builds the container, publishes the prompt to Prompt Management as a numbered version, and deploys.
4. The new version runs in shadow beside the live one before it takes over.
5. Rollback is a redeploy of the last version. Every draft records the agent, prompt and model versions that made it.

## 6. Identity

Each agent is a non-human identity, managed by AgentCore Identity.

| Direction | How | Example |
| --- | --- | --- |
| Inbound | Runs start from the case system event when an alert is assigned, and carry the assigned analyst's Entra ID identity; every run is tied to that person | Alert assigned to an analyst; the run carries their identity |
| Outbound | Own workload identity and IAM role per agent, with only its own tools | Screening can't query transactions |
| Credentials | AgentCore token vault; short-lived, scoped to one alert, never in code or config | Token expires when the case step ends |
| On behalf of | The analyst's identity rides with each tool call; the agent sees no more than the analyst could | A restricted customer stays hidden from both |
| Audit | Every action logs agent ID, analyst and trace ID | Which agent did what, for whom |

## 7. Tools

| Tool | Used by | Access | Approval |
| --- | --- | --- | --- |
| Case system: read alert | Workflow, which hands the alert and a customer summary (customer lookup) to Triage | Assigned alerts only | None |
| Customer and KYC lookup | Diligence | Parties on the alert plus leads raised in this run, read only | None |
| Transaction query and analytics | Transactions | Accounts on the alert plus leads raised in this run, read only | None |
| Sanctions, PEP and adverse media | Screening | Read only, pinned version | None |
| Policy and typology search (knowledge base) | Workflow, retrieving for Triage and Drafter | Read only | None |
| Source record check | Workflow, as code; results go to Checker | Read only | None |
| Case system: save draft and notes | Workflow | Assigned alerts only | None |
| Case system: close alert | Workflow | Assigned alerts only | Analyst approves |
| Lodge with AUSTRAC | Nobody: analyst only | Not an agent tool | Human step |

Credentials are short-lived and scoped to one alert, and no agent can pass on more access than it holds.

## 8. Handoffs

Every handoff is a fixed JSON schema, versioned in the repo under schemas/. The workflow validates each output against its schema before passing it on; anything that doesn't validate counts as a failure.

| Handoff | From → to | Holds |
| --- | --- | --- |
| Evidence plan | Triage → investigators | Alert ID, typology, confidence, the checks each investigator must cover |
| Findings | Each investigator → Drafter and Checker | Each finding as a claim plus its source: system, record ID, field and value; leads for the next round (new parties or accounts); open questions; checks not done, with the reason |
| Draft | Drafter → Checker | SMR narrative in AUSTRAC's sections, every factual sentence linked to finding IDs; plus a recommendation (lodge, close or escalate) with reasons. For a close, a closure rationale replaces the SMR narrative, and the Checker checks either |
| Verdict | Checker → workflow | Pass or fail; each failed check with the sentence and the reason |
| Case package | Workflow → case system | Draft, findings, verdict, the versions of every agent, prompt and model used, and the trace ID |

A claim without a source can't enter a draft. That's what lets code check every fact.

## 9. Failures

| Failure | What happens |
| --- | --- |
| Tool error or timeout | Retry once with backoff; if it fails again, record the check as not done and carry on |
| Step limit or token cap hit | Stop the agent and keep what it found so far, marked incomplete |
| Output fails its schema | Ask the agent once more; if it fails again, mark the step failed |
| Agent comes back empty | Treated as incomplete, never as "nothing found" |
| Checker fails the draft twice | Send to the analyst marked failed, with the Checker's reasons |
| Model or AgentCore unavailable | The workflow waits and retries within the alert's time budget, then hands the alert to the analyst for manual work |
| Kill switch on | No agent runs; alerts go straight to analysts |

Whatever fails, the alert always reaches an analyst, with a banner saying what's missing. Nothing fails silently, and the SMR deadline clock is never paused for the agents.

## 10. Analyst step

The workflow pauses with a Step Functions task token, held by the case system, until the analyst acts.

| Outcome | What happens |
| --- | --- |
| Approve | The case system builds the SMR file (schemas/smr.v1); the analyst lodges it in AUSTRAC Online; the run ends |
| Close | The alert closes with the analyst's reason; the run ends |
| Escalate | The alert moves to the investigator queue with the case package; the run ends |
| Reject draft | The reason is recorded for evals; the analyst works the alert manually; the run ends |

Approval is bound to the alert ID and the draft's hash, so it can't be reused. The deadline watch tells the analyst's team leader when an undecided alert is inside its escalation threshold: 12 hours left on a 24-hour terrorism financing deadline, one business day left otherwise (decision 0084); the task token times out one day after the deadline, leaving the alert open in the case system for manual work.

An approval or an accepted closure made faster than the draft could be read opens a supervisor check once the decision is on record (decision 0100). The decision stands and the SMR file is ready straight away.

## 11. Example alert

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
