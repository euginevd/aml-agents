# Dependencies

What the app needs from the landing zone and from the bank's own systems.

## 1. Landing zone

The app asks for its accounts through the landing-zones repo, as a request file, and gets:

- Accounts amla-dev, amla-test and amla-prod (app code `amla`), with the guardrails, tags and budgets that come with vending.
- The deploy role trusting only the aml-agents repo, and Entra groups for the team.
- A permissions boundary, a tool gateway and memory in each account, and Haiku, Sonnet and Opus on the approved-model list with the right to create inference profiles under the amla-\<env> prefix (tables below).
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
| Models | Claude Haiku, Sonnet and Opus on the approved-model list (default deny), and the right to create application inference profiles under the amla-\<env> prefix with the cost tags; invocation logs to the log archive. The app builds one profile per model, amla-\<env>-syd-haiku, -sonnet and -opus (decision 0092). The landing zone's one vended Sonnet profile, amla-\<env>-syd, is no longer used |
| Memory | AgentCore Memory with a 30-day expiry and the account's key; vended, but this app doesn't use it and its agent roles can't reach it (decision 0081) |
| Repo starter | README, AGENTS.md, infra/, app/, evals/ and a deploy workflow: plan on pull requests, evals/run.sh must pass, then deploy environment by environment with a reviewer on prod |
| Platform-wide | Approved-model SCP (GR-13), no direct internet (GR-02), Bedrock Guardrails as a backstop, and the AI kill switch (an SCP on suspended accounts) |

Five changes were needed in the landing-zones repo before phase 1: the request file's criticality, environments, test budget and agents list (each new agent gets its identity through this Modify request), and network vending, which the landing zone has planned but not built: the request form asking for a VPC with on-premises connectivity and no internet, and the ai-agent blueprint adding that VPC with S3 and DynamoDB gateway endpoints and a Cloud WAN attachment. Interface endpoints are already shared from infra-network. The app's rules say not to build networks itself.

## 2. Bank systems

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
