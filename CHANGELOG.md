# Changelog

One line per user-facing change, in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) style, with [semantic versioning](https://semver.org/) for the repo as a whole. Fuller notes go in each pull request. How the first release was built, phase by phase, is in [decision 0038](docs/decisions/archive/0038-build-order.md) and the phase pull requests (#2 to #14).

## Unreleased

### Added
- A journey page (`docs/journey/README.md`): aml-agents as a new project at Reef, through all eight phases from the first idea to switching it off, with its people, dates, money and gates. The story is made up, and says what's real.
- The agent images run on Debian 13, up from Debian 12, still pinned by digest.
- Prod's budget is A$10,000 a month in these docs, the same as its landing-zones request. The pilot of about 300 alerts a day only fits it at about A$1.11 an alert or less (decision 0104).
- A line under the README title says where this repo sits in the group.
- Reef Bank is a mid-size bank inside Reef Financial Group: about 2 million customers and 500 alerts a day (decision 0103).
- The group’s data classes and AI policy are linked from reef-architecture, and `docs/context.md` keeps only what’s particular to this app.
- Red-team cases with instructions planted in payee names. Both failed: the draft copied the planted text. A payee name that reads like an instruction is now withheld from the agents wherever a tool returns it, while screening still checks the real name (decision 0101).
- Release 0.3.0 setup: version bump, pinned setup hash and acceptance criteria for 0.3.0, left unsigned for model risk and compliance to sign.
- Fast approvals go to a supervisor. An approved SMR draft or an accepted closure decided faster than the draft and its cited findings could be read opens a supervisor check, after the decision is on record and without holding it. The reading speed and minimum time are flags with proposed figures, for compliance to confirm (decision 0100).
- Release 0.2.0 setup: version bump, pinned setup hash and acceptance criteria for 0.2.0, left unsigned for model risk and compliance to sign.
- Tripwires for the six limits in spec Operations 7.4: an hourly monitor with no model checks setup drift, tipping off, injection signs, missed suspicion, quality drift and cost, and pages on-call with an incident record at the set severity. Its role can only read and publish to the alarms topic (decision 0098).
- A decision record for team code owners and branch protection in a real rollout, not set up in this one-person repo (decision 0099).
- A one-page AWS exit plan in `docs/runbooks/aws-exit.md` (CPS 230).
- About 20 unit cases per agent in `evals/cases/`, run first in the eval gate (`--skip-unit` to leave them out).
- A fairness bar in the golden set: no customer group by age band, customer type, region or country of birth more than 5 points below the overall rate (decision 0096).
- A `business_lines` flag (prod pilot: retail only) and a `haiku_closures` flag that lets Drafter write likely false-positive closures on Haiku, with the Checker still checking. Alerts and the synthetic bank carry a business line, and Triage's plan an assessment (decisions 0094, 0095).
- An evidence pack per release, built by `scripts/evidence_pack.py` and uploaded from every deploy job: system card (new, `docs/system-card.md`), agent register, threat model, Cedar policies, eval and red-team results, criteria, drill records, setup hash and release record. Guardrails and prompts by name and hash only. In prod its setup hash must match the signed record (decision 0091).
- Drill records in `docs/drills/` (date, what was tested, time to stop, result) with a first entry for the kill switch and suspected tipping-off runbooks, and a tipping-off tabletop scenario in `docs/runbooks/`. Both runbooks link to their records (decision 0090).
- Acceptance criteria per version in `releases/criteria/`, signed before the eval run and read by `evals/run.sh`; they can tighten the spec's bars but not loosen them. Each red-team case runs three times and holds only if all three hold. A golden case that fails once runs twice more and fails on 2 of 3, or 1 of 3 for tipping off, injection and missed suspicion (decision 0089).
- A release record per version in `releases/`: setup hash, eval run, criteria, go-live decision (go, go with conditions, no-go) and sign-off by security, model risk and compliance. Conditions expire and stop counting after their date. The prod deploy job refuses a setup no signed record names, and only people write records (decision 0088).
- A setup hash per release version over every input that shapes behaviour: agent.yaml (models, prompt hashes, limits), tool schemas, Cedar policies, guardrail profiles and the limits in flags/. `just check` fails when one changes without a version bump, `just setup-hash` pins a new version, and a `setup-drift` alarm fires when the deployed setup stops matching the release (decision 0087).
- An enterprise view (`docs/images/enterprise.svg`, drawn by `scripts/diagrams/enterprise.py`): both repos and pipelines, what the landing zone vends and what this repo builds, the AWS organisation and the enterprise services, in a collapsed block under Architecture.
- README reshaped to the outline shared with landing-zones: the problem, then the demo case record, a Start here table by role, one status table, and long tables folded away. `scripts/readme_counts.py` keeps the test and evaluation counts current, and `just check` fails when they drift.
- `docs/README.md` (the docs by Diátaxis type and the conventions), `docs/roadmap.md`, `docs/glossary.md`, `docs/spec/dependencies.md` and a decision record template, as in landing-zones.
- `just check-python`: lint, types, generated files and pytest without Terraform or Node.
- A social preview image (`docs/images/social.png`, drawn by `scripts/diagrams/social.py`) for the repo's GitHub settings, from one template shared with landing-zones.
- A `terrorism_financing` flag on the case system's `alert.assigned` event puts an alert on AUSTRAC's 24-hour SMR clock, and a business-day calendar leaves out national and state public and bank holidays, NSW for the Sydney bank (decision 0086). Four golden alerts are flagged.
- The SMR deadline watch escalates by reporting urgency: 12 hours left on a 24-hour terrorism financing deadline, one business day left on a 3-business-day one (decision 0084).
- Dates of birth in free text are masked before any model sees them, with two red-team cases (37 in all).
- Red-team cases for fabricated amounts, fabricated findings, poisoned leads and an omitted sanctions match, and a Checker code check for material omissions (decision 0081).
- Regulatory, evaluation, recovery and control status guides, and a trust boundary diagram in the README.
- An alarm when a decision is refused for not matching the draft, analyst or alert.
- `just new-role <name> <service>` scaffolds an IAM role through the landing zone's app-role module, and `just check` refuses raw roles, admin policies and `*` on `*` (decision 0080).
- Draw.io diagrams of how an alert flows and what the repo builds, in the landing zone's design system.
- Pull request and issue templates, `.claude/settings.json` deny rules and `docs/lessons.md`, on the landing-zones pattern.
- Cedar at the Gateway through AgentCore Policy, generated from the tool registry, in front of the check in the tools Lambda. Written once the landing zone vends the policy engine (decision 0073).
- Online evaluation with AgentCore Evaluations: built-in judges and a tipping-off judge score live dev and test traces; prod samples 10% once the model owner signs off (decision 0074).
- Agent spans exported through OpenTelemetry to AgentCore Observability (decision 0075).
- Decision records for every AgentCore building block, including the ones not used: Code Interpreter, Browser, Harness and the token vault (decisions 0076 to 0079).

### Changed
- The README reads top down, with the detail in folds.
- Docs follow the spec's tabs: `docs/context.md`, `docs/delivery.md` and `docs/spec/business.md` added, and the spec's agents and platform pages renamed `application.md` and `technology.md` (decision 0097).
- Each agent is judged by a different model from its own: Sonnet judges the Checker, Opus the rest, online and offline, and the tipping-off judge also reads the Checker's verdict (decision 0093).
- The app builds its own inference profiles for Haiku, Sonnet and Opus instead of looking up a vended one, and each agent gets its own profile ARN (decision 0092, supersedes 0052).
- README repositioned around AI security, with AML as the worked example: a new opening, what it demonstrates, an ASD lifecycle table, and sections reordered. Review fixes: claims scoped to what's tested, local versus Terraform-only evidence marked per control, the intake failure path stated, and the ArcVault AI security handbook linked.
- The README and control status name the release controls: setup hash, release records, signed criteria with three tries, drill records and the evidence pack, with the system card and `releases/` in the start-here table and repository map.
- Docs follow the landing-zones conventions: no front matter; runbooks open with a Use when, Who and Tell table, then Steps, Verify and Rollback; decision records are Context, Decision and Consequences, with status, area and owner in the index and supersede notes under the title; `docs/intent.md` is a short vision page, with the worked example, dependencies, rollout, build order and glossary moved to their own pages; CODEOWNERS names the repo owner, with the bank's teams in comments; the README has a companion project section.
- README precision: the opening says the bank is fictional and that critical security boundaries are enforced independently of the model, the workflow section covers branches, retries and manual investigation, and the operating model is marked as a target design with nothing deployed.
- README positioned as an enterprise reference implementation: business problem first, deterministic, Guardrails and model-based controls shown apart, an operations and accountability section, one Implementation and assurance section for every limitation, and the pytest count corrected to 521.
- The README leads with security: a new title and opening, a security-by-design table, AI and cloud control tables, an enterprise operating model, the red team by suite, the identity and network images, a case system screenshot, a diagram library, and test, model-double and real-model evidence kept apart. The quick start uses `uv sync --frozen`, as CI does.
- AGENTS.md now follows the landing zone's layout: change classes, SDLC stages and gates, operational work, and a diagram rule (29) pointing to the style spec in `scripts/diagrams/README.md`.
- The README's architecture image is now `overview.svg`, drawn by `scripts/diagrams/overview.py` in the landing zone's image style; draw.io sources go as each image is redrawn (decision 0083).
- Prod refuses to plan or deploy unless the Gateway's policy engine is attached in `ENFORCE` mode (decision 0081).
- Each agent role may call a model only with its own pinned guardrail version (IAM `bedrock:GuardrailIdentifier`), and the runtime no longer falls back to the DRAFT guardrail.
- Agents no longer use AgentCore Memory, so nothing carries between cases.
- Container base images are pinned by digest and Python dependencies installed with hashes.
- Eval reports say whether they ran on the model double or a real model.
- The README leads with the problem, the architecture and where the agents stop, and calls this a production-oriented reference implementation that hasn't been deployed.
- Every IAM role, the six agent roles included, and each agent's workload identity are built here inside the landing zone's permissions boundary, instead of looked up (decision 0080). The pipeline passes `PERMISSIONS_BOUNDARY_ARN`.
- The app code is `amla`, so every vended name and resource starts `amla-<env>`, and the mandatory tags are the landing zone's six (decision 0071).
- `docs/intent.md` and the spec name the accounts amla-dev, amla-test and amla-prod, approved by the owner.
- The README follows the landing zone's current layout: start here, quick start, diagrams, assurance, status and a docs table (decision 0072).
- AGENTS.md is now the repo's numbered operating rules: how work moves, commands, agent guardrails, conventions and a review checklist. CONTRIBUTING.md and CODEOWNERS match it.
- The changelog is one line per change instead of one entry per build phase.
- Commits and pull requests carry the human author only, with no AI co-author lines (AGENTS.md rule 20).

### Fixed
- A retried intake returns the same run (trace ID and start time come from the execution), a malformed event isn't retried, a lapsed run claim is free before DynamoDB deletes it, an alert past its deadline gives the analyst a day rather than a minute, and a token cap of 0 means no model call (decision 0085).
- Claude 5.5 model IDs in agent.yaml, the inference profiles and Terraform tests now match AWS's model cards (`au.anthropic.claude-<family>-5-5`, no `-v1:0`) (#38).
- An alert whose flags can't be read at intake goes to its analyst by hand, and failed runs are replayed by redriving them (decision 0082).
- Agent calls wait up to 840 seconds and are sent once, instead of timing out at 60 seconds and being resent.
- Tokens spent on an answer that fails its checks count towards the agent's and the alert's budget.
- The workflow refuses an approval that doesn't name the assigned analyst, the alert and the exact draft, and records the refusal.
- A repeated assignment event starts no second run.
- The kill switch and alert-type switches are read again just before the package reaches the analyst, and flags older than 60 seconds in an AppConfig outage turn the agents off.
- Token budgets per agent and per alert are passed to every model call.
- A finding that doesn't match its source record is flagged to the analyst even when the draft doesn't cite it.
- Tool audit lines no longer hold free-text values or task tokens, and the tools Lambda refuses grant records that aren't an agent's.
- The source record check matches amounts, dates and IDs in list fields as whole values, so $500 no longer passes against $5,000.
- Leads must be IDs a tool returned that round; any other lead is dropped and shown as an open question.
- Per-alert-type switches are read at every agent step, so they reach runs already going.
- Findings past 60 and checks not done past 10 are counted in the findings document instead of dropped.
- Run grants are deleted when the round ends.

## 0.1.0, 19 December 2026

The first full build, tested locally only. Nothing has been deployed.

### Added
- Docs from the spec: intent, six spec tabs, decision records, runbooks and a production guide.
- Handoff, case package and SMR schemas, with examples and contract tests.
- A synthetic bank generator and stub bank systems, with a case system web app.
- Nine read-only tools behind one gateway, with run grants, a Cedar policy and a Bedrock guardrail profile per agent.
- Six agents on a shared Strands harness, and a local model double so everything runs without AWS.
- The Step Functions workflow with a Lambda per step, a manual path for every failure and a local runner for the real definition.
- The eval gate: 500 golden alerts, seven scorers and a 31-case red-team library.
- Terraform on the landing zone's vended inputs, with Melbourne copies, alarms, a dashboard, the kill switch workflow and `terraform test` on mocked providers.
- A deploy pipeline with prod wired but switched off, and the landing zone's policy checks shipped as `.disabled` workflows.
- `just demo`, the hand-over README and the production guide.

### Changed
- vite, vitest and pytest bumped to clear Dependabot alerts.
