# Changelog

One line per user-facing change, in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) style, with [semantic versioning](https://semver.org/) for the repo as a whole. Fuller notes go in each pull request. How the first release was built, phase by phase, is in [decision 0038](docs/decisions/0038-build-order.md) and the phase pull requests (#2 to #14).

## Unreleased

### Added
- `just new-role <name> <service>` scaffolds an IAM role through the landing zone's app-role module, and `just check` refuses raw roles, admin policies and `*` on `*` (decision 0080).
- Draw.io diagrams of how an alert flows and what the repo builds, in the landing zone's design system.
- Pull request and issue templates, `.claude/settings.json` deny rules and `docs/lessons.md`, on the landing-zones pattern.
- Cedar at the Gateway through AgentCore Policy, generated from the tool registry, in front of the check in the tools Lambda. Written once the landing zone vends the policy engine (decision 0080).
- Online evaluation with AgentCore Evaluations: built-in judges and a tipping-off judge score live dev and test traces; prod samples 10% once the model owner signs off (decision 0074).
- Agent spans exported through OpenTelemetry to AgentCore Observability (decision 0075).
- Decision records for every AgentCore building block, including the ones not used: Code Interpreter, Browser, Harness and the token vault (decisions 0076 to 0079).

### Changed
- Every IAM role, the six agent roles included, and each agent's workload identity are built here inside the landing zone's permissions boundary, instead of looked up (decision 0080). The pipeline passes `PERMISSIONS_BOUNDARY_ARN`.
- The app code is `amla`, so every vended name and resource starts `amla-<env>`, and the mandatory tags are the landing zone's six (decision 0071).
- `docs/intent.md` and the spec name the accounts amla-dev, amla-test and amla-prod, approved by the owner.
- The README follows the landing zone's current layout: start here, quick start, diagrams, assurance, status and a docs table (decision 0072).
- AGENTS.md is now the repo's numbered operating rules: how work moves, commands, agent guardrails, conventions and a review checklist. CONTRIBUTING.md and CODEOWNERS match it.
- The changelog is one line per change instead of one entry per build phase.
- Commits and pull requests carry the human author only, with no AI co-author lines (AGENTS.md rule 20).

### Fixed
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
