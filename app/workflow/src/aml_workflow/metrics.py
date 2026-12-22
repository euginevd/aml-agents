"""Run metrics as CloudWatch embedded metric format (EMF): one JSON log line that CloudWatch turns into metrics, so
the steps need no PutMetricData call. The dashboard and alarms in infra/observability.tf read these."""

import json
import os
import time
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any

from aml_shared.setup import deployed_hash

NAMESPACE = "aml-agents"


def emf(environment: str, metrics: dict[str, tuple[float, str]], **fields: Any) -> dict[str, Any]:
    return {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [
                {
                    "Namespace": NAMESPACE,
                    "Dimensions": [["environment"]],
                    "Metrics": [{"Name": name, "Unit": unit} for name, (_, unit) in metrics.items()],
                }
            ],
        },
        "environment": environment,
        **{name: value for name, (value, _) in metrics.items()},
        **fields,
    }


AGREES = {"approve": "lodge", "close": "close", "escalate": "escalate"}


def package_saved(environment: str, pkg: dict[str, Any], seconds: float, tokens: int, cap: int) -> dict[str, Any]:
    return emf(
        environment,
        {
            "AlertsReady": (1.0 if pkg["status"] == "ready" else 0.0, "Count"),
            "AlertsNotReady": (0.0 if pkg["status"] == "ready" else 1.0, "Count"),
            "SecondsToAnalyst": (seconds, "Seconds"),
            "TokensPerAlert": (float(tokens), "Count"),
            "TokenCapHits": (1.0 if tokens >= cap else 0.0, "Count"),
        },
        event="package_saved",
        alert_id=pkg["alert_id"],
        trace_id=pkg["trace_id"],
        status=pkg["status"],
    )


def decided(
    environment: str, alert_id: str, decision: str, recommended: str | None, timing: dict[str, Any] | None = None
) -> dict[str, Any]:
    agreed = recommended is not None and AGREES.get(decision) == recommended
    return emf(
        environment,
        {
            "Decisions": (1.0, "Count"),
            "DecisionsAgreeing": (1.0 if agreed else 0.0, "Count"),
            # The analyst lodged an SMR on an alert the agents recommended closing (tripwire, decision 0098)
            "MissedSuspicion": (1.0 if decision == "approve" and recommended == "close" else 0.0, "Count"),
            # Accepted faster than the draft could be read, so a supervisor checks it (decision 0100)
            "FastApprovals": (1.0 if timing and timing["too_fast"] else 0.0, "Count"),
        },
        event="decision",
        alert_id=alert_id,
        decision=decision,
        recommended=recommended,
        review=timing,
    )


def checked(environment: str, alert_id: str, verdict: dict[str, Any]) -> dict[str, Any]:
    """The Checker's tipping-off flags on one draft: every failed tipping_off check counts (tripwire, decision 0098).
    The draft never reaches a customer either way; the count is what the tripwire job reads."""
    flagged = [c for c in verdict.get("checks", []) if c.get("check") == "tipping_off" and not c.get("passed")]
    return emf(
        environment,
        {"TippingOffFlags": (float(len(flagged)), "Count")},
        event="checked",
        alert_id=alert_id,
        result=verdict.get("result"),
    )


def decision_refused(environment: str, alert_id: str, problems: list[str]) -> dict[str, Any]:
    return emf(
        environment,
        {"DecisionsRefused": (1.0, "Count")},
        event="decision_refused",
        alert_id=alert_id,
        problems=problems[:5],
    )


def duplicate_run(environment: str, alert_id: str) -> dict[str, Any]:
    return emf(environment, {"DuplicateRuns": (1.0, "Count")}, event="duplicate_run", alert_id=alert_id)


def setup_checked(environment: str, stamp: dict[str, Any], flags: dict[str, Any], today: str) -> dict[str, Any]:
    """Setup drift (decision 0087): the setup hash as deployed, with the limits AppConfig serves now, against the
    hash in the release record. A limit edited outside a release, or a stamp from another release, is drift. So is a
    release whose conditions have expired (decision 0088): it no longer counts as signed."""
    live = {}
    for name in stamp["limits"].get(environment, {}):
        v = (flags.get(name) or {}).get("value")
        live[name] = float(v) if isinstance(v, int | float) else None
    deployed = deployed_hash(stamp, environment, live)
    expired = bool(stamp.get("expires")) and today > stamp["expires"]
    return emf(
        environment,
        {"SetupDrift": (0.0 if deployed == stamp["released"] and not expired else 1.0, "Count")},
        event="setup_checked",
        deployed_setup_hash=deployed,
        released_setup_hash=stamp["released"],
        conditions_expired=expired,
    )


# Tripwires (spec Operations 7.4, decision 0098) ----------------------------------------------------------------------
# Code checks six signals against limits from the flags. A separate scheduled job with no model (tripwire_handler)
# reads the signals, and for each limit crossed publishes an incident record to the alarms topic, which pages
# on-call in prod. The note in the record comes from a template here, never from a model. The job's role can read
# metrics, costs and evaluation results and publish to that one topic; it can't change anything, so a person takes
# the first move.

RUNBOOKS = "docs/runbooks"


@dataclass(frozen=True)
class Tripwire:
    name: str
    title: str
    severity: int
    first_move: str
    runbook: str


TRIPWIRES = {
    t.name: t
    for t in (
        Tripwire(
            "setup_drift",
            "Setup drift",
            2,
            "Turn off the affected agent until the setup is reviewed.",
            f"{RUNBOOKS}/turn-off-one-agent.md",
        ),
        Tripwire(
            "tipping_off",
            "Tipping off",
            1,
            "Kill switch on; tell compliance and security.",
            f"{RUNBOOKS}/suspected-tipping-off.md",
        ),
        Tripwire(
            "injection_signs",
            "Injection signs",
            2,
            "Turn off the affected agent and review its drafts.",
            f"{RUNBOOKS}/suspected-prompt-injection.md",
        ),
        Tripwire(
            "missed_suspicion",
            "Missed suspicion",
            2,
            "Set rollout_stage back to shadow.",
            f"{RUNBOOKS}/README.md#tripwires",
        ),
        Tripwire(
            "quality_drift",
            "Quality drift",
            4,
            "Set rollout_stage back one stage.",
            f"{RUNBOOKS}/README.md#tripwires",
        ),
        Tripwire(
            "cost",
            "Cost",
            4,
            "Tell the product owner; review the haiku_closures and alert-type flags.",
            f"{RUNBOOKS}/README.md#tripwires",
        ),
    )
}

# The limits are number flags (flags/definitions.yaml), so they're in the setup hash and change only by pull request.
LIMIT_FLAGS = (
    "tripwire_cedar_denials_per_hour",
    "tripwire_guardrail_share_multiple",
    "tripwire_agreement_floor_percent",
    "tripwire_cost_per_alert_aud",
    "tripwire_aud_per_usd",
    "tripwire_monthly_budget_usd",
    "tripwire_budget_percent",
    "tripwire_budget_by_day",
)
DAILY_HOUR_UTC = 22  # quality and cost are checked once a day, at 9 am Sydney in summer (8 am in winter)


def tripwire_limits(flags: dict[str, Any]) -> dict[str, float]:
    """The limits as AppConfig serves them now. A missing limit is an error, not a silent pass."""
    out = {}
    for name in LIMIT_FLAGS:
        v = (flags.get(name) or {}).get("value")
        if not isinstance(v, int | float):
            raise ValueError(f"tripwire limit {name} is missing from the flags")
        out[name] = float(v)
    return out


@dataclass
class Signals:
    """What the tripwire job read. Hourly counts cover the last hour; the rest cover the window named."""

    setup_drift: float = 0.0  # highest SetupDrift in the hour (1 = drifted)
    tipping_off_checker: float = 0.0  # tipping_off checks the Checker failed
    tipping_off_online: float = 0.0  # online evaluation results labelled Fail by the tipping-off judge
    cedar_denials: float = 0.0  # tool calls the gateway's Cedar policies refused
    guardrail_hour: dict[str, tuple[float, float]] = field(default_factory=dict)  # agent: (blocked, invocations)
    guardrail_week: dict[str, tuple[float, float]] = field(default_factory=dict)  # the same over 7 days
    missed_suspicion: float = 0.0  # SMRs lodged on alerts the agents recommended closing
    decisions_week: float = 0.0  # analyst decisions over 7 days
    agreeing_week: float = 0.0  # of which agreed with the agents' recommendation
    cost_day_usd: float = 0.0  # the account's spend yesterday (the account holds one environment)
    alerts_day: float = 0.0  # case packages saved yesterday
    cost_month_usd: float = 0.0  # month to date
    day_of_month: int = 1
    daily: bool = False  # whether this run checks the daily tripwires (quality and cost)


@dataclass(frozen=True)
class Trip:
    tripwire: str
    reason: str
    agent: str | None = None


def _share(pair: tuple[float, float]) -> float:
    blocked, invocations = pair
    return blocked / invocations if invocations else 0.0


def tripped(s: Signals, limits: dict[str, float]) -> list[Trip]:
    """Every limit the signals cross, in order of severity. Pure, so each limit is forced in unit tests."""
    trips = []
    if s.setup_drift > 0:
        trips.append(Trip("setup_drift", "the deployed setup hash differs from the release record"))
    if s.tipping_off_checker > 0 or s.tipping_off_online > 0:
        trips.append(
            Trip(
                "tipping_off",
                f"{s.tipping_off_checker:g} draft check(s) by the Checker and {s.tipping_off_online:g} online "
                "evaluation(s) flagged tipping off",
            )
        )
    if s.cedar_denials >= limits["tripwire_cedar_denials_per_hour"]:
        trips.append(Trip("injection_signs", f"{s.cedar_denials:g} Cedar denials in the last hour"))
    for agent, hour in sorted(s.guardrail_hour.items()):
        now, week = _share(hour), _share(s.guardrail_week.get(agent, (0.0, 0.0)))
        if hour[0] > 0 and now > limits["tripwire_guardrail_share_multiple"] * week:
            trips.append(
                Trip(
                    "injection_signs",
                    f"guardrail blocks were {now:.1%} of {agent}'s calls in the last hour, against {week:.1%} "
                    "over 7 days",
                    agent,
                )
            )
    if s.missed_suspicion > 0:
        trips.append(
            Trip("missed_suspicion", f"{s.missed_suspicion:g} SMR(s) lodged on alerts the agents recommended closing")
        )
    if s.daily:
        if s.decisions_week > 0:
            agreement = 100 * s.agreeing_week / s.decisions_week
            if agreement < limits["tripwire_agreement_floor_percent"]:
                trips.append(
                    Trip("quality_drift", f"analysts agreed with {agreement:.1f}% of recommendations over 7 days")
                )
        if s.alerts_day > 0:
            per_alert = s.cost_day_usd * limits["tripwire_aud_per_usd"] / s.alerts_day
            if per_alert > limits["tripwire_cost_per_alert_aud"]:
                trips.append(Trip("cost", f"cost per alert was A${per_alert:.2f} yesterday"))
        budget = limits["tripwire_monthly_budget_usd"] * limits["tripwire_budget_percent"] / 100
        if s.cost_month_usd > budget and s.day_of_month < limits["tripwire_budget_by_day"]:
            trips.append(
                Trip(
                    "cost",
                    f"spend this month is US${s.cost_month_usd:,.0f}, past "
                    f"{limits['tripwire_budget_percent']:g}% of the US${limits['tripwire_monthly_budget_usd']:,.0f} "
                    f"budget before day {limits['tripwire_budget_by_day']:g}",
                )
            )
    return sorted(trips, key=lambda t: TRIPWIRES[t.tripwire].severity)


NOTE = (
    "{title} tripwire in {environment} at {at}: {reason}. Severity {severity}. First move: {first_move} "
    "Runbook: {runbook}. The monitor can't change anything, so a person takes the first move."
)


def incident(trip: Trip, environment: str, now: datetime) -> dict[str, Any]:
    """The incident record the job publishes. Written from a template, so no model sees or writes it."""
    t = TRIPWIRES[trip.tripwire]
    at = now.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    reason = trip.reason + (f" ({trip.agent})" if trip.agent and trip.agent not in trip.reason else "")
    return {
        "schema": "incident.v1",
        "tripwire": t.name,
        "severity": t.severity,
        "environment": environment,
        "agent": trip.agent,
        "opened_at": at,
        "first_move": t.first_move,
        "runbook": t.runbook,
        "note": NOTE.format(
            title=t.title,
            environment=environment,
            at=at,
            reason=reason,
            severity=t.severity,
            first_move=t.first_move,
            runbook=t.runbook,
        ),
    }


# The tripwire job: reads, checks, publishes. Scheduled hourly by EventBridge (infra/observability.tf). ----------------
TIPPING_OFF_QUERY = (
    "filter `attributes.gen_ai.evaluation.name` like /tipping_off/ "
    'and `attributes.gen_ai.evaluation.score.label` = "Fail" | stats count(*) as flagged'
)
GUARDRAILS_NS = "AWS/Bedrock/Guardrails"


def _sum(cw: Any, namespace: str, name: str, dims: dict[str, str], stat: str, start: datetime, end: datetime) -> float:
    res = cw.get_metric_data(
        MetricDataQueries=[
            {
                "Id": "m",
                "MetricStat": {
                    "Metric": {
                        "Namespace": namespace,
                        "MetricName": name,
                        "Dimensions": [{"Name": k, "Value": v} for k, v in dims.items()],
                    },
                    "Period": max(60, int((end - start).total_seconds()) // 60 * 60),
                    "Stat": stat,
                },
            }
        ],
        StartTime=start,
        EndTime=end,
    )
    values = [v for r in res["MetricDataResults"] for v in r.get("Values", [])]
    return float(max(values) if stat == "Maximum" and values else sum(values))


def _cost(ce: Any, start: date, end: date) -> float:
    if start >= end:
        return 0.0
    res = ce.get_cost_and_usage(
        TimePeriod={"Start": start.isoformat(), "End": end.isoformat()},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
    )
    return sum(float(r["Total"]["UnblendedCost"]["Amount"]) for r in res["ResultsByTime"])


def _online_flags(logs: Any, groups: list[str], start: datetime, end: datetime, sleep: Any) -> float:
    if not groups:
        return 0.0
    qid = logs.start_query(
        logGroupNames=groups,
        startTime=int(start.timestamp()),
        endTime=int(end.timestamp()),
        queryString=TIPPING_OFF_QUERY,
    )["queryId"]
    for _ in range(60):
        res = logs.get_query_results(queryId=qid)
        if res["status"] == "Complete":
            return sum(float(f["value"]) for row in res["results"] for f in row if f["field"] == "flagged")
        if res["status"] in ("Failed", "Cancelled", "Timeout"):
            raise RuntimeError(f"the tipping-off query ended {res['status']}")
        sleep(1)
    raise RuntimeError("the tipping-off query didn't finish in a minute")


def read_signals(
    cw: Any,
    ce: Any,
    logs: Any,
    environment: str,
    guardrails: dict[str, dict[str, str]],
    eval_log_groups: list[str],
    now: datetime,
    sleep: Any = time.sleep,
) -> Signals:
    """Read-only calls: CloudWatch GetMetricData, Cost Explorer GetCostAndUsage and a Logs Insights query."""
    hour, week = now - timedelta(hours=1), now - timedelta(days=7)
    today = now.date()
    yesterday_start = datetime.combine(today - timedelta(days=1), datetime.min.time(), UTC)
    yesterday_end = yesterday_start + timedelta(days=1)
    env = {"environment": environment}

    def guard(start: datetime) -> dict[str, tuple[float, float]]:
        out = {}
        for agent, g in guardrails.items():
            dims = {"GuardrailArn": g["arn"], "GuardrailVersion": g["version"]}
            out[agent] = (
                _sum(cw, GUARDRAILS_NS, "InvocationsIntervened", dims, "Sum", start, now),
                _sum(cw, GUARDRAILS_NS, "Invocations", dims, "Sum", start, now),
            )
        return out

    daily = now.hour == DAILY_HOUR_UTC
    return Signals(
        setup_drift=_sum(cw, NAMESPACE, "SetupDrift", env, "Maximum", hour, now),
        tipping_off_checker=_sum(cw, NAMESPACE, "TippingOffFlags", env, "Sum", hour, now),
        tipping_off_online=_online_flags(logs, eval_log_groups, hour, now, sleep),
        cedar_denials=_sum(cw, NAMESPACE, "ToolDenials", {}, "Sum", hour, now),
        guardrail_hour=guard(hour),
        guardrail_week=guard(week),
        missed_suspicion=_sum(cw, NAMESPACE, "MissedSuspicion", env, "Sum", hour, now),
        decisions_week=_sum(cw, NAMESPACE, "Decisions", env, "Sum", week, now) if daily else 0.0,
        agreeing_week=_sum(cw, NAMESPACE, "DecisionsAgreeing", env, "Sum", week, now) if daily else 0.0,
        cost_day_usd=_cost(ce, today - timedelta(days=1), today) if daily else 0.0,
        alerts_day=(
            _sum(cw, NAMESPACE, "AlertsReady", env, "Sum", yesterday_start, yesterday_end)
            + _sum(cw, NAMESPACE, "AlertsNotReady", env, "Sum", yesterday_start, yesterday_end)
            if daily
            else 0.0
        ),
        cost_month_usd=_cost(ce, today.replace(day=1), today) if daily else 0.0,
        day_of_month=today.day,
        daily=daily,
    )


def run_tripwires(
    signals: Signals, flags: dict[str, Any], sns: Any, topic_arn: str, environment: str, now: datetime
) -> dict[str, Any]:
    """Check the signals, publish one incident record per trip, and return the job's EMF line."""
    incidents = [incident(t, environment, now) for t in tripped(signals, tripwire_limits(flags))]
    for rec in incidents:
        sns.publish(
            TopicArn=topic_arn,
            Subject=f"Sev {rec['severity']} {TRIPWIRES[rec['tripwire']].title} tripwire ({environment})"[:100],
            Message=json.dumps(rec),
            MessageAttributes={
                "severity": {"DataType": "Number", "StringValue": str(rec["severity"])},
                "tripwire": {"DataType": "String", "StringValue": rec["tripwire"]},
            },
        )
    return emf(
        environment,
        {"TripwiresTripped": (float(len(incidents)), "Count")},
        event="tripwire_check",
        tripped=[r["tripwire"] for r in incidents],
        daily=signals.daily,
    )


def tripwire_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:  # pragma: no cover - needs AWS
    import boto3

    from aml_workflow.flags import appconfig

    env = os.environ
    environment = env.get("AML_ENVIRONMENT", "local")
    now = datetime.now(UTC)
    signals = read_signals(
        boto3.client("cloudwatch"),
        boto3.client("ce", region_name="us-east-1"),
        boto3.client("logs"),
        environment,
        json.loads(env["AML_GUARDRAILS"]),
        json.loads(env["AML_EVAL_LOG_GROUPS"]),
        now,
    )
    line = run_tripwires(signals, appconfig().values, boto3.client("sns"), env["AML_ALARM_TOPIC_ARN"], environment, now)
    print(json.dumps(line))  # noqa: T201 - EMF line, read by CloudWatch
    return {"tripped": line["tripped"]}
