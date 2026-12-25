# 0081. Final remediation pass: fail closed, bind decisions, budget the alert

**Status:** Superseded by [0112](../0112-safeguards.md), 25 December 2026. Accepted 20 December 2026.

Partly supersedes [0016](0016-memory.md) (its consequence: no agent uses memory).

## Context

A last review of the controls before hand-over, with no AWS account, found places where a control was described but didn't hold in code or Terraform:

- Prod would deploy without the Gateway's policy engine and only print a notice, so the first Cedar layer could be missing in prod without anyone choosing that.
- The agent roles could call Bedrock with no guardrail, or with any inference profile in the account. The guardrail was only as strong as the code in the container.
- The agent roles could read and write every AgentCore Memory session in the account, though no agent uses memory. Decision 0016 says one session per case; nothing enforced that.
- The decision that resumes a run wasn't checked against the run. Anything holding the task token could record an approval for another draft, analyst or alert.
- EventBridge delivers at least once, and each delivery started a fresh run for the same alert.
- The Package step didn't read the switches, so a run switched off after its last agent step still put a draft in front of the analyst. A failed or too-frequent AppConfig poll failed the step.
- The `tokens_per_agent` flag was never read, and the alert's token cap was only checked between rounds, so the Drafter and Checker could run well past it.
- A finding whose cited value didn't match its record was flagged only if the draft cited it. The draft could also leave out a sanctions or PEP list match entirely, and the proof case did.
- The tool audit line logged the cited value (a name or quoted note) and the workflow's task token.

## Decision

1. Prod fails closed on Gateway policy. Terraform refuses to plan prod without `policy_engine_id`, and the pipeline refuses prod unless the gateway's engine is in `ENFORCE` mode. Dev and test may still run on the tools Lambda's Cedar check alone.
2. Each agent role may invoke models only with its own pinned guardrail version (`bedrock:GuardrailIdentifier`), only through its own inference profile, and is denied any model call without that guardrail. The runtime no longer falls back to the guardrail's `DRAFT` version.
3. The agents get no AgentCore Memory access, and no `AML_MEMORY_ID`. Each step gets its context from the workflow. This supersedes decision 0016's consequence; the decision itself (nothing carries across cases) now holds by construction.
4. The Decision step checks that the decision is for this run's alert, by its assigned analyst, and that an approval names the draft hash this run saved. Anything else is recorded as refused, closes nothing and raises the `decision-refused` alarm.
5. Intake claims `run#<alert>#<analyst>` for its Step Functions execution in the grant table, with a conditional write. A repeated event ends at once; a retry inside the same execution keeps its claim. The tools Lambda ignores items in that table that aren't grants, and refuses any grant whose caller isn't an agent.
6. Package reads the kill switch and the alert type's switch before saving; if either is off, the run goes to the manual path and the draft is withheld. Flags are polled at most every 15 seconds; if AppConfig fails, the last flags stand for up to 60 seconds, then the kill switch reads as on.
7. Every agent call carries a token budget: the smaller of what's left of the agent's cap (`tokens_per_agent`) and the alert's (`tokens_per_alert`, split three ways for the investigators). With nothing left, the step is skipped and the analyst gets a banner.
8. The Checker's code adds `material_omission`: every finding that cites a sanctions or PEP list entry must be cited in the draft, whatever the outcome. The package adds a banner for any finding whose source check failed. The Drafter prompt (version 2) says the same.
9. Tool audit lines keep IDs, fields and dates, not cited values, packages or task tokens.

## Rationale

Each of these is a control the docs already claimed. Making them hold in code and IAM is cheaper than explaining the gap to model risk, and none adds a service, an agent or a framework.

## Implications

The red-team library has an evidence file (fabricated amounts and findings, a poisoned lead, an omitted list match) whose adversaries rewrite the double's answers, so they test the controls rather than the double. A guardrail version change now changes each agent role's policy in the same apply. The landing zone must vend the policy engine before prod can deploy. Stale flags can last up to 15 seconds in normal running and up to 60 seconds in an AppConfig outage. A token budget is checked before each model call, so one call can still run past it by up to its `max_tokens`.
