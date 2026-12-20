# Recovery acceptance criteria

What has to be true after any recovery (a fail-over to Melbourne, a restore, a rollback or a replay) before the agents go back on. The steps are in the runbooks ([fail over](../runbooks/fail-over-to-melbourne.md), [roll back](../runbooks/roll-back.md), [replay](../runbooks/replay-alerts.md)); this page is how the incident lead knows the recovery worked. None of it has been drilled, because nothing has been deployed.

The kill switch stays on until every criterion below is met and recorded in the incident ticket. Analysts work alerts by hand in the meantime; the agents are never the only path.

## In-flight cases

| Criterion | How to check |
| --- | --- |
| Every alert assigned during the outage has exactly one outcome: a package, a manual banner, or a decision | Compare the case system's assigned alerts for the window with `package_saved` and `duplicate_run` metric lines and Step Functions executions |
| No run resumed with a decision for the wrong draft or analyst | The `decision-refused` alarm stayed clear, or each refusal is explained |
| Runs that were waiting for an analyst still wait, or ended with `timed_out` and the alert left open | `list-executions` for `RUNNING`, and audit records with `timed_out` |
| Replayed alerts didn't start a second run for the same alert and analyst | Failed runs were redriven, not started again (decision 0082), and a repeat ends in the `Duplicate` state |
| No run grant outlived its step | The grant table holds no `grant_id` older than 20 minutes, other than `run#` claims |

## Evidence integrity

| Criterion | How to check |
| --- | --- |
| Audit objects are under their original object lock and retention | `get-object-retention` on a sample from before and after the outage |
| Replication caught up with no failures | S3 replication metrics show no pending or failed operations for the audit and artefacts buckets |
| Every saved package's `draft_hash` matches its draft | Recompute on the packages saved during the window |
| Prompts and agent versions in the packages match the deployed commit | `versions` in each package against the release |

## Encryption access

| Criterion | How to check |
| --- | --- |
| The workflow, tools and agent roles can decrypt with the environment's KMS key in the region they now run in | A canary run in dev of the recovered configuration, then the proof case |
| Replicas in Melbourne are readable with the Melbourne key | Read a sample audit object from the replica bucket |
| Nobody widened a key policy or role to get through the outage | Diff of IAM and key policies against the last release |

## Regulatory deadlines

| Criterion | How to check |
| --- | --- |
| No SMR deadline was missed, or each miss is reported to the compliance officer | Alerts whose `deadline_at` fell in or soon after the outage, against decisions recorded |
| No deadline moved during the recovery | The case system's `deadline_at` for those alerts matches the original `alert.assigned` events |
| Alerts inside their escalation threshold (12 hours left on a 24-hour deadline, one business day otherwise) went to analysts by hand at the start of the outage | The deadline watch's metric lines, and the analysts' team leader's confirmation |
| The compliance officer has been told if any deadline was at risk | Incident ticket |

## Then

Turn the agents back on through the kill-switch workflow, watch the first ten runs reach analysts, and record the recovery time against the four-hour target (spec Operations 5).
