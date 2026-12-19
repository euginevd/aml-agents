"""The stub Lambda adapter: both API payload formats, and the case system's event and decision hooks."""

import json
from typing import Any

import pytest
from aml_stubs import lambda_handler
from aml_stubs.app import make_bank


class Recorder:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def put_events(self, **kw: Any) -> None:
        self.calls.append(("put_events", kw))

    def send_task_success(self, **kw: Any) -> None:
        self.calls.append(("send_task_success", kw))


def test_rest_payload_strips_the_system_prefix() -> None:
    req = lambda_handler.request(
        {
            "httpMethod": "GET",
            "path": "/core-banking/accounts/ACC-000001",
            "pathParameters": {"proxy": "accounts/ACC-000001"},
            "queryStringParameters": {"from": "2026-01-01"},
            "headers": {"X-Trace-Id": "t"},
            "body": None,
        }
    )
    assert (req.method, req.path, req.query) == ("GET", "/accounts/ACC-000001", {"from": "2026-01-01"})


def test_http_payload() -> None:
    req = lambda_handler.request(
        {"requestContext": {"http": {"method": "POST"}}, "rawPath": "/screen", "body": json.dumps({"name": "x"})}
    )
    assert (req.method, req.path, req.body) == ("POST", "/screen", {"name": "x"})


def test_handler_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STUB_SYSTEM", "case-system")
    monkeypatch.setattr(lambda_handler, "_bank", make_bank())
    res = lambda_handler.handler(
        {"httpMethod": "GET", "pathParameters": {"proxy": "alerts/ALT-000001"}, "headers": {}}, None
    )
    assert res["statusCode"] in (200, 403) and res["headers"]["Content-Type"] == "application/json"


def test_assign_publishes_and_decision_returns(monkeypatch: pytest.MonkeyPatch) -> None:
    rec = Recorder()
    monkeypatch.setenv("AML_EVENT_BUS", "aml-agents-dev")
    event = {"source": "bank.case-system", "detail-type": "alert.assigned", "detail": {"alert_id": "ALT-000001"}}
    lambda_handler.publish_event(event, rec)
    lambda_handler.return_decision("token-1", {"decision": "close"}, rec)
    (k1, put), (k2, sent) = rec.calls
    assert k1 == "put_events" and put["Entries"][0]["EventBusName"] == "aml-agents-dev"
    assert put["Entries"][0]["DetailType"] == "alert.assigned"
    assert json.loads(put["Entries"][0]["Detail"]) == {"alert_id": "ALT-000001"}
    assert k2 == "send_task_success" and sent == {"taskToken": "token-1", "output": json.dumps({"decision": "close"})}
