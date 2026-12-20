"""SMR deadline watch (spec Operations 2): every hour, count runs still waiting for an analyst whose alert is inside
its escalation threshold, and emit it as a metric the alarm watches. Scheduled by EventBridge.

The threshold follows the reporting urgency (decision 0084). AUSTRAC gives 24 hours from forming the suspicion for
terrorism financing and 3 business days for any other suspicion. An alert whose deadline window is 24 hours or less
is on the 24-hour clock and escalates once 12 hours or less remain; any other alert escalates with one business day
left."""

import json
import os
from datetime import UTC, datetime, timedelta
from typing import Any

from aml_workflow.metrics import emf


def business_days_left(now: datetime, deadline: datetime) -> float:
    """Business days (Monday to Friday) from now to the deadline, in fractions of a day; negative once it's past."""
    if deadline <= now:
        return -(now - deadline).total_seconds() / 86400
    days, t = 0.0, now
    while t < deadline:
        step = min(deadline, (t + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0))
        if t.weekday() < 5:
            days += (step - t).total_seconds() / 86400
        t = step
    return days


URGENT_WINDOW = timedelta(hours=24)  # AUSTRAC: terrorism financing SMRs, 24 hours from forming the suspicion
URGENT_ESCALATE = timedelta(hours=12)  # half the 24-hour window, so the team leader has time to act
STANDARD_ESCALATE = 1.0  # business days left of the 3-business-day window


def _time(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def urgency(detail: dict[str, Any]) -> str:
    """`24_hours` when the case system's deadline window is 24 hours or less, else `3_business_days`. A missing
    raised_at reads as urgent, so a malformed alert escalates early rather than late."""
    if "raised_at" not in detail:
        return "24_hours"
    window = _time(detail["deadline_at"]) - _time(detail["raised_at"])
    return "24_hours" if window <= URGENT_WINDOW else "3_business_days"


def near_deadline(executions: list[dict[str, Any]], now: datetime) -> list[dict[str, Any]]:
    out = []
    for ex in executions:
        detail = json.loads(ex["input"]).get("detail", {})
        if "deadline_at" not in detail:
            continue
        deadline = _time(detail["deadline_at"])
        clock = urgency(detail)
        hours_left = (deadline - now).total_seconds() / 3600
        days_left = business_days_left(now, deadline)
        if deadline - now <= URGENT_ESCALATE if clock == "24_hours" else days_left <= STANDARD_ESCALATE:
            out.append(
                {
                    "alert_id": detail.get("alert_id"),
                    "deadline_at": detail["deadline_at"],
                    "urgency": clock,
                    "hours_left": round(hours_left, 1),
                    "days_left": round(days_left, 2),
                }
            )
    return out


def check(client: Any, state_machine_arn: str, now: datetime, environment: str) -> dict[str, Any]:
    running = []
    for page in client.get_paginator("list_executions").paginate(
        stateMachineArn=state_machine_arn, statusFilter="RUNNING"
    ):
        for ex in page["executions"]:
            running.append(client.describe_execution(executionArn=ex["executionArn"]))
    near = near_deadline(running, now)
    return emf(
        environment,
        {"AlertsNearDeadline": (float(len(near)), "Count"), "RunsWaiting": (float(len(running)), "Count")},
        event="deadline_watch",
        alerts=near[:50],
    )


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:  # pragma: no cover - needs AWS
    import boto3

    line = check(
        boto3.client("stepfunctions"),
        os.environ["AML_STATE_MACHINE_ARN"],
        datetime.now(UTC),
        os.environ.get("AML_ENVIRONMENT", "local"),
    )
    print(json.dumps(line))  # noqa: T201 - EMF line, read by CloudWatch
    return {"near_deadline": line["AlertsNearDeadline"]}
