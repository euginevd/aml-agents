# AWS exit plan

| | |
| --- | --- |
| Use when | AWS is down for longer than the four-hour recovery time (spec Operations 5), changes its terms in a way the bank can't accept, or the bank decides to leave. AWS is a material service provider under APRA CPS 230. |
| Who | The product owner owns the plan and reviews it yearly. The incident lead invokes the fallback; the product owner and platform team run the rebuild, through the change advisory board. |
| Tell | The compliance officer, the head of financial crime and the bank's CPS 230 owner when the plan is invoked; the risk committee through the executive sponsor if the exit is permanent. |

## Steps

1. Fall back to manual work: analysts work every alert by hand, the path already drilled with the [kill switch](kill-switch.md). Nothing about an alert depends on the agents.
2. Keep what moves as it is: prompts (`app/agents/*/prompt.md`), schemas (`schemas/`), evals and red team (`evals/`), the synthetic data generator (`data/`) and the agent and workflow code (`app/`). They live in Git, not in AWS.
3. Export the audit record from immutable storage (the audit bucket, with its Melbourne copy) into the bank's own records store, and keep it seven years from each alert's decision, as the AML/CTF Act requires.
4. Rebuild what's AWS-specific on the new platform: AgentCore (runtime, gateway, identity, policy, evaluations), Step Functions, Bedrock and their Terraform in `infra/`. Plan on about 12 months.
5. Before any agent drafts again, run the golden set and red team (`just eval`) on the new platform against signed criteria, and take the rebuild through model risk as a material change.

## Verify

Analysts are clearing the queue by hand inside the SMR deadlines, the exported audit record opens and matches its hashes, and the new platform passes `just eval` before it takes any alerts.

## Rollback

If AWS recovers or the terms are settled before the rebuild goes live, stay on AWS: turn the agents back on per the [kill switch](kill-switch.md) runbook and [replay](replay-alerts.md) the alerts that missed them.
