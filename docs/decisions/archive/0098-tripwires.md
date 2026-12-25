# 0098. Tripwires

**Status:** Superseded by [0120](../0120-monitoring-and-cost.md), 25 December 2026. Accepted 21 December 2026.

Extends [0065](0065-monitoring.md).

Prod's budget is now A$10,000 a month, not US$10,000 ([0104](0104-prod-budget.md)).

## Context

The spec's Operations 7.4 sets six tripwires, each with a limit, a severity and a first move: setup drift, tipping off, injection signs, missed suspicion, quality drift and cost. The alarms in 0065 cover some of the signals but page without a severity or first move, and three signals weren't measured at all: the Checker's tipping-off flags, the online tipping-off judge's results, and SMRs lodged on alerts the agents said to close. Cost was measured only as tokens.

## Decision

1. The workflow emits two more metrics: `TippingOffFlags` from each Checker verdict, and `MissedSuspicion` when the analyst lodges an SMR on an alert whose draft recommended closing.
2. The limits are number flags in `flags/definitions.yaml` (`tripwire_*`): 3 Cedar denials an hour, guardrail blocks above twice their 7-day share, agreement below 90% over 7 days, cost per alert above A$1.50 a day, and spend past 80% of US$10,000 before the 20th. Being number flags, they're in the setup hash, so changing one is a release. Setup drift and tipping off trip on any occurrence and have no limit to tune.
3. `aml_workflow/metrics.py` checks the signals against the limits in plain code (`tripped`), and writes an incident record from a template (`incident`): tripwire, severity, environment, agent where known, first move, runbook and a one-line note.
4. A separate job, the tripwire monitor, runs hourly from the workflow image. It reads CloudWatch metrics, Cost Explorer and a Logs Insights count over the online evaluation results, and publishes one record per trip to the alarms topic, which pages on-call in prod. Quality and cost are checked once a day. No model is involved anywhere in the job.
5. The monitor's role can read metrics, costs, evaluation results and its flags, publish to the alarms topic, use the key that topic needs, and write its own logs. Nothing else: no X-Ray or network-interface rights, so it runs outside the VPC (it handles no bank data). A Terraform test fails if any other non-read action is added.

## Alternatives

- CloudWatch alarms alone. They page, but can't carry a severity, first move and note per tripwire, and can't read Cost Explorer or the evaluation results.
- A model writes the note, as the spec says. Left out so the monitor has no model access at all; the decided limits and first moves fit a template.

## Implications

Each tripwire opens an incident at its severity with the first move written down, and a person takes that move from the runbook, because the monitor can't change anything. The spec has a model write the note once a tripwire trips; here the note is a template, so the incident path has no model to fail, be injected or run up cost, and the record says exactly what was measured. A model-written summary can be added later in the incident tool, outside the monitor.

Cost Explorer bills in US$, so the A$ cost limit uses an exchange rate flag (`tripwire_aud_per_usd`) that finance sets. Cost Explorer covers the whole account, which holds one environment. A tripwire that stays crossed pages again each hour (each day for quality and cost) until it's fixed; deduplication belongs to the paging tool. With no decisions or no alerts in the window, quality and cost per alert don't trip.
