# Rotate or revoke agent credentials

| | |
| --- | --- |
| Use when | An agent's role or workload identity may be misused, or a run grant leaked. |
| Who | Security decides; this repo's owners replace agent roles and identities; on-call handles grants. |
| Tell | Security and the platform team. |

## Steps

1. There are no stored keys: agents use their vended IAM roles and short-lived tokens. To cut off an agent now, [turn it off](turn-off-one-agent.md).
2. Revoke its active sessions: add a deny-before-now condition (`aws:TokenIssueTime`) to the agent's role in `agents.tf`, as in the landing zone's break-glass runbook.
3. Run grants expire with their step (decision 0049). To kill one early, delete its item from `amla-<env>-run-grants`.
4. If the role or workload identity itself is suspect, replace it here in a pull request (a new name forces a new one); the pipeline creates it inside the vended boundary. Never by hand.

## Verify

CloudTrail shows the role's old sessions denied; the gateway logs `no_grant` for the deleted grant.

## Rollback

Remove the deny condition once the cause is fixed.
