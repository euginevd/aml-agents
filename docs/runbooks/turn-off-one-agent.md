# Turn off one agent

| | |
| --- | --- |
| Use when | One agent produces bad output (a guardrail spike, wrong facts, a failed eval) and the others are fine. |
| Who | The on-call engineer or the model owner. The model owner approves the pull request. |
| Tell | The model owner and the analysts' team leader. |

## Steps

1. Raise a pull request adding `env: {<env>: false}` to `agent_<name>_enabled` in `flags/definitions.yaml`, then `just generate`. Merge it; the deploy applies the flag all at once.
2. If it can't wait for a deploy, ask the product owner to approve the kill switch instead.

## Verify

Packages show "Not done by <agent>: switched off" (investigators), "There's no draft" (Drafter) or "Not checked" (Checker), and the case system marks them incomplete. A switched-off Triage sends every alert to the manual path.

## Rollback

Revert the pull request once the fix has passed `just eval`.
