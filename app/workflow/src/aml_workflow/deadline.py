"""SMR deadline watch (spec Operations 2): every hour, count runs still waiting for an analyst whose alert is within
one business day of its SMR deadline, and emit it as a metric the alarm watches. Scheduled by EventBridge."""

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


def near_deadline(executions: list[dict[str, Any]], now: datetime, within: float = 1.0) -> list[dict[str, Any]]:
    out = []
    for ex in executions:
        detail = json.loads(ex["input"]).get("detail", {})
        if "deadline_at" not in detail:
            continue
        deadline = datetime.fromisoformat(detail["deadline_at"].replace("Z", "+00:00"))
        left = business_days_left(now, deadline)
        if left <= within:
            out.append(
                {"alert_id": detail.get("alert_id"), "deadline_at": detail["deadline_at"], "days_left": round(left, 2)}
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
