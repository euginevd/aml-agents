# 0065. Monitoring and alarms

**Status:** Superseded by [0120](../0120-monitoring-and-cost.md), 25 December 2026. Accepted 19 December 2026.

## Context

Operations 2 names the signals but not how they're measured, and two don't map straight onto CloudWatch: a week-on-week drop in acceptance, and deadlines held by the case system.

## Decision

The workflow steps write run metrics as CloudWatch embedded metric format lines (namespace `aml-agents`): alerts ready or not, seconds to the analyst, tokens per alert, token cap hits, decisions and decisions that agree with the recommendation. Tool denials are counted from the gateway's audit lines. Alarms, all to one SNS topic whose subscribers include on-call in prod: any alert over 15 minutes to its analyst; failed workflow runs; more than 5% of alerts not ready in an hour; any tool denial; a guardrail intervening above its anomaly band; analyst agreement below its anomaly band; any token cap hit and average tokens per alert above 60% of the cap; and any alert within one business day of its SMR deadline, counted hourly by a deadline watch over the waiting runs. One dashboard per environment shows them all. Tool-call audit lines are copied from the log groups to the audit bucket under audit-log/ through Firehose.

## Rationale

Closest to Operations 2 and Assurance 6.

## Implications

Acceptance is measured as agreement between the analyst's decision and the recommendation, because edits to a draft aren't visible to the app; a 10-point week-on-week drop is approximated by the anomaly band on the daily rate, and the monthly model risk report has the weekly figure. Deadlines are counted from the runs still waiting, which covers every alert the agents touched; the case system remains the deadline's owner. Holidays aren't counted as non-business days yet.
