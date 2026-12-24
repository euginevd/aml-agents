# Technology

The AWS build on the vended account: Bedrock AgentCore, models, network, the pipeline and the repo layout.

*Everything runs privately in the app account; only the tool gateway reaches the bank (AWS architecture · one app account between the bank and the landing zone)*

```mermaid
flowchart LR
  subgraph Bank
    CS[Case system]
    BS[Bank systems]
  end
  subgraph App account
    EB[EventBridge] --> SF[Step Functions]
    SF --> RT[AgentCore Runtime x6]
    RT --> GW[AgentCore Gateway]
    RT --> BR[Bedrock inference profile]
    RT --> GR[Guardrails]
    SF --> KB[Knowledge Bases]
  end
  subgraph Landing zone
    NET[Network hub and endpoints]
    LOG[Log archive and SIEM]
  end
  CS --> EB
  GW --> BS
  SF --> CS
  RT -. private endpoints .-> NET
  SF -. logs .-> LOG
```

Alerts come in from the case system, the workflow runs the agents, tools reach bank systems only through the gateway, and model calls go only to the app's own Bedrock inference profiles, one per model, over a private endpoint.

## 1. Services

| Need | Service | How it's used |
| --- | --- | --- |
| Workflow | AWS Step Functions | Runs the fixed order, the parallel step, the QA loop and the analyst wait; every run is a visual audit trail |
| Agent runtime | AgentCore Runtime | One container per agent, one microVM per session, own identity |
| Tools | AgentCore Gateway | Bank systems exposed as MCP tools, read only, behind one front door |
| Credentials | AgentCore Identity | Short-lived, per-alert tokens; no stored keys |
| Tool rules | AgentCore Policy | Cedar rules on which agent may call which tool, checked outside the model |
| Models | Bedrock, bedrock-runtime endpoint | Converse API on the app's application inference profiles, one per model (built by this app), through the Bedrock VPC endpoint; inference kept in Australia |
| Guardrails | Bedrock Guardrails | Prompt attack, PII masking and grounding checks on every model call, with a profile per agent |
| Policy knowledge | Bedrock Knowledge Bases | AML program, typology guides and AUSTRAC guidance only; no customer data |
| Memory | AgentCore Memory, short-term only | Context lasts one case; nothing carries across customers |
| Prompts | Git, published to Bedrock Prompt Management | Written and reviewed in the repo; the pipeline publishes numbered versions; never edited in the console |
| Evals | AgentCore Evaluations | Scores each agent against the golden alert set before release and on live traffic |
| Observability | AgentCore Observability, CloudWatch, CloudTrail | One trace per alert; model invocation logging on |

## 2. Endpoint

Agents call bedrock-runtime, which AWS recommends for new applications. The newer bedrock-mantle endpoint runs on the same inference engine and price; it adds OpenAI-compatible APIs and server-side tools like web search, none of which this design wants. Revisit if a model the bank needs is only offered there.

## 3. Models

| Agent | Model | Why |
| --- | --- | --- |
| Triage | Claude Haiku | Fast, cheap, a narrow classification job |
| Diligence, Transactions, Screening | Claude Sonnet | Reasoning over records and patterns |
| Drafter | Claude Sonnet | Long, cited narrative |
| Checker | Claude Opus | Opus if the Australian inference profile offers it, otherwise Sonnet with its own prompt and settings; different from the Drafter, so it isn't marking its own work |

Each agent pins an exact model version in its agent.yaml and calls it through that model's application inference profile (amla-\<env>-syd-haiku, -sonnet or -opus), copied from the au. profile so inference stays in Sydney and Melbourne (decision 0092). A model change is a material change: evals, model risk sign-off, then shadow running. In the prod pilot, Haiku writes the closure rationale for alerts Triage marks likely\_false\_positive, when the haiku\_closures flag is on; the Drafter's agent.yaml lists both models, and the Checker still checks every draft (decision 0095).

## 4. Other notes

- Lodging: generate the SMR file (schemas/smr.v1) for a person to upload; no agent lodges.
- No computer use: every tool is an API call, which is easier to limit and audit.

## 5. Demo

| Part | Build |
| --- | --- |
| Case system stub | Web app: static front end on S3 and CloudFront, API on API Gateway and Lambda, alerts and drafts in DynamoDB |
| Bank system stubs | Customer, KYC, transactions and screening APIs as Lambdas over synthetic data, exposed through AgentCore Gateway |
| Synthetic data | A generator seeds customers, accounts and alerts with typologies such as structuring and mule rings |
| Sign-in | Cognito when the sandbox flag is on; Entra ID when the landing zone is present |
| Run it | One sandbox account in Sydney; deploy, raise test alerts, watch the agents draft, approve or reject in the web app, then tear down |

## 6. Flags

Two kinds. Deploy flags decide what Terraform builds; when a deploy flag is off, those resources are never created. Runtime flags live in AWS AppConfig and change behaviour without a redeploy.

| Flag | Kind | Default | What it does |
| --- | --- | --- | --- |
| sandbox | Deploy | Off | Adds Cognito sign-in so the stubs run in one standalone account; blocked in landing zone accounts |
| standalone | Deploy | Off | Stands in for landing zone pieces (VPC and endpoints, permissions boundary, tool gateway, memory) when none is present |
| agents\_enabled | Runtime | On | Master kill switch; off sends every alert straight to analysts |
| agent.\<name>.enabled | Runtime | On | Turns off one agent; its step is marked for manual work |
| rollout\_stage | Runtime | Shadow | Shadow, assisted or scale, matching the rollout in the Overview. Shadow is the prod default; dev and test default to assisted so drafts show in the stub |
| checker\_retries | Runtime | 2 | How many times a failed draft goes back to Drafter |
| knowledge\_base | Runtime | On | Lets Triage and Drafter search policy and typology guides |
| online\_evals | Runtime | On | Scores a sample of live drafts |
| business\_lines | Runtime | Retail in prod; all three in dev and test | Which business lines (retail, business, wealth) the agents work in; alerts from any other line go straight to analysts. The prod pilot is retail only (Operations 4) |
| haiku\_closures | Runtime | On in prod, off elsewhere | Haiku writes closures for alerts Triage marks likely\_false\_positive; the Checker still checks them |

A third deploy flag, stubs, builds the stub case system, bank systems and synthetic data generator. It's on in dev, test and sandbox, and a precondition blocks it in prod.

Runtime flags live in flags/ as one AppConfig feature-flag file per environment. Each flag has a name, a type (boolean, number, one of a set of values, or a list from a set), a default, allowed values or a range, and an owner. AppConfig validators reject anything outside the range, so a typo can't switch off the Checker or set the token cap to zero.

## 7. Network

- Agents run in AgentCore Runtime attached to the account's private subnets; no internet route.
- Model calls go to Bedrock through its VPC endpoint, on the app's application inference profiles; the landing zone's service control policy requires the endpoint and allows only approved models.
- Bank systems are reached through AgentCore Gateway over the landing zone's private network to on-premises.
- Gateway endpoints for S3 and DynamoDB sit in the VPC. Interface endpoints (Bedrock, AgentCore, Step Functions, EventBridge, AppConfig, Secrets Manager, KMS, CloudWatch, ECR) come from the landing zone's shared endpoints VPC in infra-network, reached over Cloud WAN and resolved through its private hosted zones.
- Egress is denied by default; the landing zone's inspection layer logs anything that tries.

*Nothing in the VPC reaches the internet; the only way out is the hub (Network · one private VPC per account)*

```mermaid
flowchart LR
  subgraph VPC[App VPC, private subnets only]
    RT[AgentCore Runtime]
    L[Lambda tool targets]
    GE[S3 and DynamoDB gateway endpoints]
  end
  VPC -->|Cloud WAN| EP[Shared interface endpoints in infra-network]
  VPC -->|Cloud WAN| FW[Hub inspection firewall] --> ONP[On-premises bank systems]
```

Only the agents and Lambda functions sit inside the VPC; managed services are reached through endpoints, and anything leaving the account goes through the hub's inspection firewall.

## 8. Environments

| Environment | Account | Data | Purpose |
| --- | --- | --- | --- |
| Dev | amla-dev | Synthetic | Build and unit tests |
| Test | amla-test | Synthetic | Integration, golden-set evals, red teaming |
| Prod | amla-prod | Real bank systems; in this repo prod is code only and never applied | Shadow, assisted and scale stages |
| Sandbox | Any standalone account | Synthetic | Optional demo; parked for now |

One repo deploys the same code to all three accounts. The Terraform is written once; each environment has its own small settings file, its own state and its own deploy role that trusts only this repo. The pipeline promotes a release dev, then test, then prod, with a person approving before prod.

*Same code in three accounts; only data, evals and gates change (Environments · dev, test and prod)*

```mermaid
flowchart LR
  M[Merge] --> DEV[amla-dev: stubs, changed-agent evals]
  DEV --> TEST[amla-test: stubs, full golden set and red team]
  TEST -->|approval and change record; disabled in this repo| PROD[amla-prod: real systems, shadow first]
```

The resources are the same in all three: six agent containers, one workflow, the same tools, guardrails and network. AgentCore Runtime starts a microVM per session, so nothing sits idle and there's no fixed container count to size; prod just runs more sessions because it gets real alert volume. Settings differ by environment: dev and test have lower concurrency limits and budgets and short log retention; prod has higher concurrency, seven-year audit retention, and alarms that page on-call. What differs is the data behind the tools, how deeply each one is tested, who can touch it, and the gate to get in.

Each account gets one VPC in Sydney, three in all, carved from the landing zone's IP plan and attached to its network hub. The app is mostly serverless but still needs the VPC: AgentCore Runtime and the Lambdas run inside it and reach Bedrock and other AWS services through private endpoints, with no internet route.

|  | Dev | Test | Prod |
| --- | --- | --- | --- |
| Deploys | Every merge | Every release that passes dev | Approved releases only, with a change record |
| Bank systems | Stubs, synthetic data | Stubs, synthetic data | Real systems; stubs blocked |
| Evals | Changed agents only | Full golden set and red team; scores gate prod | Online evals on a sample |
| People access | Engineers, broad | Read only, break-glass to change | Read only, break-glass to change |
| Rollout stage | Not applicable | Not applicable | Starts in shadow |

Many Australian banks add a fourth, pre-production (UAT) account where the business tests on a prod-like setup. This blueprint uses three, because shadow running in prod does that job; a bank whose change process requires pre-production can add a fourth settings file and account.

## 9. Repo

```
aml-agents/               starts from the landing zone's team-repo template
  README.md  AGENTS.md  CODEOWNERS  SECURITY.md  pyproject.toml  justfile
  app/
    agents/<name>/        prompt.md, agent.yaml, src/, pyproject.toml
    workflow/             Step Functions definition
    tools/                Gateway targets and code tools
    shared/               schema loading, tracing, masking
  policies/               Cedar rules, Guardrails profile per agent
  schemas/                handoff and SMR JSON schemas
  knowledge/              AML policy and typology guides
  stubs/                  stub case system and bank systems (dev, test, sandbox only)
  data/                   synthetic data generator
  evals/                  run.sh (the deploy gate), cases/, scorers/, red-team/
  tests/                  unit, contract, integration
  infra/                  Terraform, one state per environment
  flags/                  AppConfig flag definitions
  docs/                   README.md, intent.md, roadmap.md, glossary.md, decisions/, spec/, runbooks/, guides/
  .github/workflows/      the vended deploy workflow, extended
```

The Python is one uv workspace: a root pyproject.toml and one per agent, so each container builds only what it needs. The justfile holds check, test, eval and plan, like landing-zones' scripts/check.sh. Stubs, data and knowledge sit outside app/ so nothing test-only or compliance-owned ships inside the agent containers.

How it scales: a new agent is a new folder under app/agents/ plus a Modify request for its identity; a new alert type is a typology guide, eval cases and a flag, with no new code paths; volume is handled by AgentCore starting a session per alert. If other apps (fraud, KYC review) later reuse the same pieces, app/shared/ and the scorers move to an internal package that every agent repo pins by version.

CODEOWNERS puts the right reviewers on each part:

| Path | Owners |
| --- | --- |
| app/agents/\*/prompt.md, evals/ | Model owner |
| knowledge/, schemas/smr.v1.json | Compliance officer |
| policies/ | Security |
| infra/, .github/ | Platform team |
| Everything else | Product owner's engineering team |

## 10. Pipeline

GitHub Actions, using the landing zone's deploy role for each account, with the landing zone's checks switched off until enabled:

1. Pull request: lint, unit tests, schema tests, IaC and code scanning, Terraform plan.
2. Evals: golden set on the changed agents; scores must hold.
3. Merge: build ARM64 images, scan and sign, push to ECR; publish prompts and flags.
4. Deploy to dev, then test with the full eval and red team suite.
5. Prod: the job is wired but disabled in this repo; in a bank it raises a change record, waits for approval, deploys, and new versions start in shadow.

## 11. Interfaces

| Interface | Contract |
| --- | --- |
| From the landing zone | GitHub environment variables set by vending, one environment per account: AWS\_DEPLOY\_ROLE\_ARN, AWS\_PLAN\_ROLE\_ARN, AWS\_REGION, STATE\_BUCKET, FIRST\_ENVIRONMENT, ENVIRONMENTS\_JSON, TAGS\_JSON. Vended resources are found by name with Terraform data sources: agent roles aml-agents-\<env>-agent-\<name>, the gateway aml-agents-\<env>-syd-tools, the memory and the KMS key. The inference profiles (amla-\<env>-syd-haiku, -sonnet and -opus) are built here (decision 0092). Full list in Overview 4.1 |
| Models | Bedrock Converse on the agent's model profile (section 3), through the bedrock-runtime VPC endpoint, signed with the agent's IAM role; each call passes the agent's Guardrails profile ID. Token limits and spend sit on the profiles. The app builds the profiles in every mode, standalone included |
| Other Bedrock calls | Knowledge Bases retrieval, Prompt Management reads and AgentCore Evaluations use their own VPC endpoints. The landing zone's service control policy requires Bedrock calls through VPC endpoints and allows only approved models (GR-13) |
| Intake event | EventBridge, detail-type alert.assigned; fields alert\_id, alert\_type, assigned\_analyst\_id, raised\_at, deadline\_at |
| Handoffs | JSON Schema (2020-12) in schemas/: plan.v1, findings.v1, draft.v1, verdict.v1, case-package.v1. A finding has id, agent, claim, source (system, record\_id, field, value) and confidence |
| SMR file | schemas/smr.v1: a simplified, fictional format modelled on AUSTRAC's SMR fields (reporting entity, subjects, grounds for suspicion, transactions) |
| Stub APIs | REST and JSON, one OpenAPI file each under stubs/\<name>/openapi.yaml: case system, core banking, customer and KYC, screening |
| Gateway targets | Lambda functions inside the VPC, so they can reach bank systems over the private network |

## 12. Toolchain

| Area | Choice |
| --- | --- |
| Agents and tools | Python 3.12, uv, Strands Agents SDK, ruff, mypy, pytest |
| Stub case system | React and TypeScript, built with Vite |
| Infrastructure | Terraform, one S3 backend per account with native state locking |
| Containers | ARM64, built in GitHub Actions, pushed to ECR |
| Pull request evals | Run in amla-dev through the GitHub OIDC role, with their own token budget |
| Eval judge | Claude Opus for every agent except the Checker, which Sonnet judges, so no model scores its own work (decision 0093) |

## 13. Limits

Starting values, held as runtime flags so they can be tuned without a redeploy:

| Limit | Value |
| --- | --- |
| Investigation rounds: 3. Tool calls per investigator per round | 15 |
| Tokens per agent per alert | 60,000 |
| Tokens per alert, all agents | 250,000 |
| Time per alert | 15 minutes |
| Checker retries | 2 |
| Review time before an acceptance goes to a supervisor (proposed, decision 0100) | The draft and its cited findings at 240 words a minute, at least 60 seconds |
| Monthly budget, dev and test | US$2,000 each, as requested |
| Monthly budget, prod | A$10,000 as requested, reviewed at the shadow stage (decision 0104) |
