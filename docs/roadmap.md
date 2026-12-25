# Roadmap

How the agents go live, and the order the repo was built in.

## Rollout

The agents go live in stages, and each stage has a gate to pass before the next.

*Live in stages, each behind a gate (Rollout · stages and gates)*

```mermaid
flowchart LR
  B[1. Build] -->|every eval passes| S[2. Shadow]
  S -->|80% match over 8 weeks, no critical miss| A[3. Assisted: structuring]
  A -->|intent targets for 3 months| X[4. Scale: one alert type at a time]
```

| Stage | What happens | Gate to move on |
| --- | --- | --- |
| 1. Build | Built and tested on synthetic data in dev | Every eval passes; security and model risk review the design |
| 2. Shadow | Agents draft for real alerts in prod, but analysts work as normal and never see the drafts until they've decided; results are compared | 80% of drafts match the analyst's outcome over eight weeks, with no critical miss; compliance officer signs off |
| 3. Assisted | Analysts use the drafts for one alert type, structuring | The [intent](intent.md#success-measures) targets met for three months |
| 4. Scale | More alert types, one at a time, each through shadow first | The same gate, per alert type |

## Build order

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

Before phase 1, the landing-zones repo gets the five changes in [Dependencies 1](spec/dependencies.md#1-landing-zone), so the test account exists. Done means every phase's exit test passes and the code deploys to dev and test. The prod deploy job is wired but disabled, so prod stays code only in this repo.

How each phase went is in [decision 0038](decisions/archive/0038-build-order.md).
