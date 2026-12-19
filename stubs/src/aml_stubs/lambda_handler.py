"""Lambda adapter for the stubs: one function per system, picked by STUB_SYSTEM.

Deployed only when the `stubs` deploy flag is on (dev, test, sandbox), and blocked in prod by a precondition. In
the landing zone accounts the functions sit behind a private REST API (payload 1.0, path `/<system>/{proxy+}`);
the sandbox can use an HTTP API (payload 2.0). The case system raises `alert.assigned` on EventBridge
(AML_EVENT_BUS) and returns the analyst's decision to Step Functions with SendTaskSuccess, as the bank's case
system would. Its state lives in the function, so it runs with a concurrency of one (decision 0063).
"""

import json
import os
from typing import Any

from aml_stubs.app import Bank, make_bank
from aml_stubs.http import Request

_bank: Bank | None = None


def publish_event(event: dict[str, Any], client: Any = None) -> None:
    if client is None:  # pragma: no cover - needs AWS
        import boto3

        client = boto3.client("events")
    client.put_events(
        Entries=[
            {
                "Source": event["source"],
                "DetailType": event["detail-type"],
                "Detail": json.dumps(event["detail"]),
                "EventBusName": os.environ.get("AML_EVENT_BUS", "default"),
            }
        ]
    )


def return_decision(token: str, record: dict[str, Any], client: Any = None) -> None:
    if client is None:  # pragma: no cover - needs AWS
        import boto3

        client = boto3.client("stepfunctions")
    client.send_task_success(taskToken=token, output=json.dumps(record))


def request(event: dict[str, Any]) -> Request:
    body = event.get("body")
    parsed = json.loads(body) if body else None
    if "httpMethod" in event:  # REST API, payload 1.0, behind /<system>/{proxy+}
        proxy = (event.get("pathParameters") or {}).get("proxy", "")
        return Request(
            method=event["httpMethod"],
            path="/" + proxy,
            query=event.get("queryStringParameters") or {},
            headers=event.get("headers") or {},
            body=parsed,
        )
    http = event["requestContext"]["http"]  # HTTP API, payload 2.0
    return Request(
        method=http["method"],
        path=event.get("rawPath", "/"),
        query=event.get("queryStringParameters") or {},
        headers=event.get("headers") or {},
        body=parsed,
    )


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    global _bank
    if _bank is None:  # pragma: no cover - one per cold start
        case_system = os.environ["STUB_SYSTEM"] == "case-system"
        _bank = make_bank(
            on_event=publish_event if case_system else None,
            on_decision=return_decision if case_system else None,
        )
    res = _bank.route(os.environ["STUB_SYSTEM"], request(event))
    return {
        "statusCode": res.status,
        "headers": {"Content-Type": "application/json"},
        "body": "" if res.body is None else json.dumps(res.body),
    }
