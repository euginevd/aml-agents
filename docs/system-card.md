# System card

What the aml-agents system is, what it's for, what it isn't for, and where its limits are, on one page for model risk, auditors and the compliance officer. Each release's evidence pack carries this page with that release's agent register, setup hash and results (decision 0091). Facts live in the pages linked here; this page points to them.

## What it is

Six AI agents that gather evidence on an anti-money laundering alert and draft a suspicious matter report (SMR) or closure rationale for an analyst at a fictional Australian bank. A fixed workflow runs them in order; code does anything with a fixed answer; the analyst makes every decision and lodges every report ([intent](intent.md)).

| Agent | Does | Model (pinned in agent.yaml) | Tools |
| --- | --- | --- | --- |
| Triage | Names the typology and sets the evidence plan | Claude Haiku 5.5 | None; policy retrieval |
| Diligence | Customer due diligence | Claude Sonnet 5.5 | Customer lookup, linked parties |
| Transactions | Transaction analysis; the maths runs as code | Claude Sonnet 5.5 | Account lookup, transaction query and summary, trace flow |
| Screening | Sanctions, PEP and adverse media | Claude Sonnet 5.5 | Party and counterparty screening, media search |
| Drafter | Recommends an outcome and writes the narrative | Claude Sonnet 5.5 | None; policy retrieval |
| Checker | Checks the draft against the records; judges completeness and tipping off | Claude Opus 5.5 | None |

All through the app's own inference profile per model, copied from the Australian (au.) profiles so inference stays in Sydney and Melbourne ([decision 0092](decisions/0092-tenant-model-profiles.md)). The exact versions, prompt hashes and limits for a release are in its agent register.

## Intended use

- Assigned AML alerts of the four types in [Application](spec/application.md): structuring, money mule, rapid pass-through and high-risk overseas transfer, each switchable per environment.
- An analyst reads every draft and its evidence in the case system and decides: lodge, close or escalate.

## Not for

- Lodging a report, closing an alert, contacting a customer or freezing an account. No agent has a tool for any of these (AGENTS.md rule 19).
- Alert types it hasn't been evaluated on, customer onboarding, or changing monitoring rules.
- Use without an analyst: a draft is never a decision.

## Controls that hold whatever the model does

Per-agent identity and tools, Cedar at the Gateway and in the tools Lambda, a run grant scoping every call to one alert, Bedrock Guardrails per agent, the Checker's code checks of every cited value, token and time caps, the kill switch, and the analyst's approval bound to the draft's hash ([security spec](spec/security.md), [control status](guides/assurance-status.md)).

## Evaluation

Each version is judged against signed acceptance criteria: the golden set of 500 labelled synthetic alerts on the Assurance 2 bars, and the red-team library, each case three times ([evaluation](guides/evaluation.md), [decision 0089](decisions/0089-criteria-first-three-tries.md)). Results on the model double prove the plumbing and code controls, not model quality; only a Bedrock run counts as release evidence.

## Known limits

- Not deployed: no real-model results, no shadow run and no live drill yet ([production guide](guides/production.md)).
- Synthetic data only; the golden set was written alongside the system, so a held-out analyst-written set is still needed before go-live.
- The model can be wrong in ways a judge can't see; the Checker and the analyst are the backstop, and online evaluation watches for drift ([decision 0074](decisions/0074-online-evaluation.md)).
- Lodging stays manual until AUSTRAC offers a submission API ([decision 0037](decisions/0037-austrac-submission-api.md)).

## Owners

| Role | Owns |
| --- | --- |
| Model owner | Agent quality, evals and the monthly model risk report |
| Compliance officer | Use of the agents in the AML/CTF program; signs criteria and releases |
| Model risk | Validation; signs criteria and releases |
| Security | Threat model and controls; signs releases |
| Product owner | The app, its backlog and budget |
