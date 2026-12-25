# 0085. A retried intake returns the same run, claims lapse on time, and late alerts get a day

**Status:** Superseded by [0107](../0107-workflow.md), 25 December 2026. Accepted 20 December 2026.

## Context

An external review of the repo found edge cases at intake that the tests didn't pin down:

- A retry of the Intake step made a new trace ID and a new start time. Nothing was written under the old ones, but the run's identity depended on which attempt answered.
- Intake has retries and no Catch, unlike the later steps. A malformed event was retried five times over about fifteen minutes.
- A run claim's condition checked only that the item was missing or ours. DynamoDB's TTL deletes expired items lazily, days later or not at all, so whether an expired claim still blocked a new run depended on DynamoDB's timing.
- An alert whose SMR deadline had passed more than a day before intake got a 60-second wait for the analyst, after which the run timed out.
- The runtime read a token cap of 0 as "use the agent's default".

## Decision

1. Intake takes its clock from `$$.Execution.StartTime` and its trace ID from the execution name (`uuid5`). Any attempt of the step returns the same run.
2. Intake keeps no Catch. Without a run there is no package to send, so a failed intake fails the execution, which raises the workflow-failures alarm and is redriven under the same name with its claim (decision 0082). A `SchemaError` is never retried. The local runner now applies only the first matching retrier, as Step Functions does.
3. A claim lapses at its `ttl`. The conditional write also succeeds when `ttl <= now`, so a lapsed claim is free whether or not DynamoDB has deleted it. This amends decision 0082 point 2: a claim is still never taken over while it holds. It holds until two days after the SMR deadline, a day past the analyst's wait.
4. The time budget stays independent of the deadline. The budget limits what the agents spend; the deadline watch escalates the alert (decision 0084). A late alert still gets the agents, because the SMR is still owed and a draft helps most then.
5. The analyst's wait is at least a day. An alert that arrives more than a day after its deadline waits a day from intake.
6. A token cap of 0 means no model call.

## Rationale

Each is a small change at the point of failure, with a test, and none adds a state, a service or a permission. A Catch on Intake was considered and left out: it could only end in a Fail state, which adds nothing to the failed execution and its alarm.

## Implications

A redriven intake keeps the execution's original start time, so a run redriven after its time budget goes to the analyst by hand, as later steps already did. Local runs (`LocalSystem`) now set their clock to an hour after the alert was raised, so the synthetic alerts' deadlines, claims and waits behave as they would on the day. None of this has run on AWS.
