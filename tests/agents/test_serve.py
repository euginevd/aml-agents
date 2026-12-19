"""The Runtime entrypoint's dispatch and the MCP connection to AgentCore Gateway, without AWS."""

import json
from typing import Any

import pytest
from aml_runtime.gateway import GatewayToolPort
from aml_runtime.serve import dispatch
from aml_stubs.model import MODEL_ID, ModelDouble
from conftest import scenario_alert


class Creds:
    access_key, secret_key, token = "AKIDEXAMPLE", "secret", None

    def get_frozen_credentials(self) -> "Creds":
        return self


class Session:
    region_name = "ap-southeast-2"

    def get_credentials(self) -> Creds:
        return Creds()


def test_gateway_port_signs_and_adds_the_grant() -> None:
    sent: list[tuple[dict[str, str], dict[str, Any]]] = []

    def http(url: str, headers: dict[str, str], body: str) -> dict[str, Any]:
        doc = json.loads(body)
        sent.append((headers, doc))
        if doc["method"] == "tools/list":
            return {
                "result": {
                    "tools": [
                        {
                            "name": "tools___account_lookup",
                            "description": "d",
                            "inputSchema": {
                                "type": "object",
                                "properties": {"account_id": {"type": "string"}, "_run": {"type": "string"}},
                                "required": ["account_id", "_run"],
                            },
                        }
                    ]
                }
            }
        return {"result": {"content": [{"type": "text", "text": json.dumps({"ok": True, "result": {"x": 1}})}]}}

    port = GatewayToolPort("grant-1", "https://gw.example.com/mcp", Session(), http)
    specs = port.tool_specs()
    assert [t["name"] for t in specs] == ["account_lookup"]
    assert specs[0]["inputSchema"]["properties"].keys() == {"account_id"} and specs[0]["inputSchema"]["required"] == [
        "account_id"
    ], "the model never sees the grant ID"
    assert port.call("account_lookup", {"account_id": "ACC-000001"}) == {"ok": True, "result": {"x": 1}}
    headers, doc = sent[-1]
    assert headers["Authorization"].startswith("AWS4-HMAC-SHA256") and "bedrock-agentcore" in headers["Authorization"]
    assert doc["params"] == {
        "name": "tools___account_lookup",
        "arguments": {"account_id": "ACC-000001", "_run": "grant-1"},
    }


def test_dispatch_triage() -> None:
    a = {k: v for k, v in scenario_alert("structuring_tp").items() if k != "scenario"}
    out = dispatch(
        {"agent": "triage", "input": {"alert": a, "customer": {"name": "x"}, "guidance": []}},
        ModelDouble(),
        None,
        MODEL_ID,
    )
    assert out["output"]["schema"] == "plan.v1" and out["usage"]["model_calls"] == 1


def test_dispatch_reports_model_unavailable() -> None:
    class Down(ModelDouble):
        async def stream(self, *a: Any, **kw: Any) -> Any:  # type: ignore[override]
            raise RuntimeError("ThrottlingException: slow down")
            yield {}

    a = {k: v for k, v in scenario_alert("structuring_tp").items() if k != "scenario"}
    out = dispatch({"agent": "triage", "input": {"alert": a, "customer": {}, "guidance": []}}, Down())
    assert out["error"] == "model_unavailable"


def test_dispatch_needs_tools_for_investigators() -> None:
    with pytest.raises(ValueError):
        dispatch({"agent": "diligence", "input": {"task": {}}}, ModelDouble(), None)
