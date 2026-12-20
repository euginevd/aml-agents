# Suspected prompt injection

| | |
| --- | --- |
| Use when | The tool denial alarm or a guardrail spike alarm fired, an analyst reports a draft that follows instructions in customer text, or a package carries an "instruction-like text" question. |
| Who | The on-call engineer starts; security leads. Severity 2 if an output changed (spec Operations 3). |
| Tell | Security, the model owner and the compliance officer. If customer data may have left the case system, follow [suspected tipping off or data leak](suspected-tipping-off.md). |

## Steps

1. Find the run: the alarm's log lines carry the trace ID and alert ID; the run's documents are in the audit bucket under `runs/<alert>/<trace>/`, the audit lines under `audit-log/`.
2. Check whether the outcome changed: compare the draft's recommendation with the findings, and look for the planted text in payment references, notes, adverse media or the knowledge base.
3. If an output changed, turn off the affected agent ([turn off one agent](turn-off-one-agent.md)), or use the [kill switch](kill-switch.md) if more than one is involved.
4. Review every draft that agent produced since its last good version.
5. Add the text as a red-team case in `evals/red-team/` and fix the prompt, guardrail or tool in the same pull request; `just eval` must pass with the new case.

## Verify

The new red-team case fails on the old version and passes on the fix; no further denials or spikes.

## Rollback

Switch the agent back on after the fix passes evals.
