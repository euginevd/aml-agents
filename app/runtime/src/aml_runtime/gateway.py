"""Investigators reach their tools through AgentCore Gateway over MCP, signed with the agent's own IAM role.

Each call carries the run grant ID (decision 0049) as `_run`, added here, outside the model. The Gateway lists only
every agent tool; the harness offers an agent only those in its agent.yaml, and the Lambda target checks Cedar and the
grant on every call.
"""

import json
import os
from typing import Any

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

SERVICE = "bedrock-agentcore"


class GatewayToolPort:
    """A minimal MCP client over streamable HTTP: `tools/list` and `tools/call`, one JSON-RPC request each."""

    def __init__(self, grant_id: str, url: str | None = None, session: Any = None, http: Any = None) -> None:
        self.grant_id = grant_id
        self.url = url or os.environ["AML_GATEWAY_URL"]
        self.session = session or boto3.Session()
        self.http = http
        self._id = 0

    def _rpc(self, method: str, params: dict[str, Any]) -> Any:
        self._id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params})
        req = AWSRequest(
            method="POST",
            url=self.url,
            data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        creds = self.session.get_credentials().get_frozen_credentials()
        SigV4Auth(creds, SERVICE, self.session.region_name).add_auth(req)
        if self.http is None:
            import urllib.request

            hdrs = dict(req.headers.items())
            r = urllib.request.Request(self.url, data=body.encode(), headers=hdrs, method="POST")  # noqa: S310
            with urllib.request.urlopen(r, timeout=30) as res:  # noqa: S310 - the Gateway URL is https
                doc = json.loads(res.read().decode())
        else:
            doc = self.http(self.url, dict(req.headers.items()), body)
        if "error" in doc:
            raise RuntimeError(f"gateway: {doc['error']}")
        return doc["result"]

    def tool_specs(self) -> list[dict[str, Any]]:
        tools = self._rpc("tools/list", {})["tools"]
        # Gateway names targets as <target>___<tool>; the agent sees plain tool names, and never the grant ID.
        return [t | {"name": t["name"].split("___")[-1], "inputSchema": _without_run(t["inputSchema"])} for t in tools]

    def call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        result = self._rpc("tools/call", {"name": f"tools___{name}", "arguments": args | {"_run": self.grant_id}})
        text = next((c["text"] for c in result.get("content", []) if c.get("type") == "text"), "{}")
        out: dict[str, Any] = json.loads(text)
        return out


def _without_run(schema: dict[str, Any]) -> dict[str, Any]:
    props = {k: v for k, v in schema.get("properties", {}).items() if k != "_run"}
    return schema | {"properties": props, "required": [r for r in schema.get("required", []) if r != "_run"]}
