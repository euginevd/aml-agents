# 0082. Failed runs are redriven, agent calls wait for the step, and failed answers count

**Status:** Superseded by [0107](../0107-workflow.md), 25 December 2026. Accepted 20 December 2026.

## Context

A review after decision 0081 found three places where the workflow didn't do what the docs say:

- Intake claims the alert, then reads the flags. If AppConfig was down on a cold Lambda the run failed with the claim held, and the new execution the replay runbook asked for ended as a duplicate. Any other failed run had the same problem, so its alert could never be replayed.
- The call to AgentCore Runtime used boto3's defaults: a 60-second read timeout and its own resends. The step allows 900 seconds, so a longer investigation would have been cut off and started again beside the first.
- An answer that failed its checks twice reported no usage, so its tokens never came off the alert's budget.

## Decision

1. If the flags can't be read at intake, the run goes to the manual path with a banner, on the default limits from `flags/definitions.yaml`. Intake also retries any other error, as the Manual step does; a retry is the same execution, so it keeps its claim.
2. Failed runs are replayed with Step Functions' redrive, not a new execution. A redrive keeps the execution name, so the claim still matches. Claims are never deleted or taken over.
3. The AgentCore client waits 840 seconds, under the Lambda's 900, and sends once. Throttling, service errors and failed connections read as `ModelUnavailable`, which the state machine retries. A read timeout isn't retried: the alert goes to the analyst as out of time.
4. A failed answer carries its usage back, and the workflow adds it to the agent's and the alert's count.

## Rationale

Redrive needs no new code or permissions in the app, and keeps the one-run-per-alert control whole. Letting a new execution take over a failed one's claim would need the app to judge whether the old run is really dead.

## Implications

A run can be redriven for 14 days, and only on the definition it started with; past that the analyst works the alert by hand. When Triage's answer fails, the run goes manual and its package doesn't show those tokens, but no later step can spend against them. The timeout and the redrive haven't been tried on AWS.
