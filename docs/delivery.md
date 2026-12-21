# Delivery

How aml-agents gets built and moved into use (TOGAF Phases E and F).

## 1. Build

Claude Code built the repo from the design doc in this order, one pull request at a time, each merged once its checks passed. A phase was done only when its exit test passed in dev.

| Phase | Builds | Exit test |
| --- | --- | --- |
| 1. Skeleton | The vended team-repo starter, repo layout, toolchain, the vended deploy workflow extended (lint, tests, scans, plan), state in the vended buckets | Clean plan in dev; pipeline green on an empty change |
| 2. Contracts | Handoff schemas, SMR schema, stub OpenAPI specs, intake event, flag definitions | Schema and contract tests pass |
| 3. Data and stubs | Synthetic data generator, stub bank systems, stub case system web app, the standalone stand-ins and sandbox sign-in (deploying the sandbox stays parked) | Same seed gives the same bank; stubs pass their contract tests |
| 4. Tools and identity | Gateway targets on the vended gateway, Cedar policies, agent roles and workload identities built inside the vended permissions boundary, each with only its own tools | Each agent can call only its own tools; deny tests pass |
| 5. Agents | Six agents: prompts, configs, Strands code, containers | Each agent passes its unit evals, about 20 cases each (Technology 15) |
| 6. Workflow | Intake, Step Functions, analyst step, failure paths | Money mule proof case runs end to end; every failure path ends with an analyst |
| 7. Evals | Golden set, scorers, red team library, online eval sampling | Every Assurance 2 bar met |
| 8. Operations | Dashboards, alarms, runbooks, runtime flags, kill switch, Melbourne copies for prod | Kill switch drill passes |
| 9. Hand-over | Landing zone checks wired but off, docs/ exported from the design doc, README in the landing-zones structure | Independent review finds no blockers |

Before phase 1, the landing zone vended the accounts and pushed the team-repo starter into the aml-agents repo, and the build started from it. After hand-over, the release controls in Operations 7 were added. Every phase’s exit test passes locally, on the stubs, the model double and mocked providers; nothing has been deployed to a real account. What’s still to build is on the design doc’s Changes tab. The prod deploy job is wired but disabled, so prod stays code only in this repo.

### 1.1 README

The README follows landing-zones: a centred title, a one-line pitch, badges (Terraform, AWS provider, tests, licence) and quick links; then Why, How it works (a Mermaid diagram), What it builds, Layout (a folder table), Test it (the commands), Guides and Licence. Same plain tone, and the same note that the bank and its data are fictional and the repo would normally be private. docs/ mirrors landing-zones too: intent.md, decisions/ with an index, spec/, runbooks/ and guides/, plus the three files in section 3.

## 2. Migration

The move from today’s manual process (Vision 2.1) to the target runs through the rollout stages in Vision 4.2, one alert type at a time.

- **Baseline:** analysts work every alert by hand.
- **Transitions:** shadow, then assisted. Each stage starts only when its gate is met, and the rollout\_stage flag (Technology 6) sets it.
- **Target:** scale, with agents drafting for every alert type in scope.
- **Fallback:** the kill switch returns any stage to the baseline in one step (Operations 6).

## 3. Docs

Context, Delivery and Glossary go in the repo as docs/context.md, docs/delivery.md and docs/glossary.md, beside intent.md, spec/ and decisions/ (the full map is the repo map at the top of Context). In the repo, docs/ holds the copies kept current: a design change starts in the design doc, goes on its Changes tab, and reaches docs/ in the same pull request as the code.
