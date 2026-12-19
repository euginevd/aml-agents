"""AgentCore Gateway Lambda target for every tool (decision 0049).

The Gateway passes the tool's arguments as the event and the tool name in the client context. The model never
supplies who it is acting for or what is in scope: the agent harness adds a `_run` grant ID outside the model, and
the handler looks the grant up in the run-grant table the workflow writes before each round. The grant names the
agent, alert, analyst, trace and in-scope parties, and expires when the step ends.
"""

import json
import os
import time
from typing import Any, Protocol

from aml_tools.gateway import ToolGateway
from aml_tools.knowledge import BedrockKnowledgeBase
from aml_tools.scope import Scope
from aml_tools.tools import AGENT_TOOLS
from aml_tools.transport import HttpTransport

SEPARATOR = "___"


class GrantStore(Protocol):
    def get(self, grant_id: str) -> dict[str, Any] | None: ...


class DynamoGrantStore:
    def __init__(self, table: str | None = None, client: Any = None) -> None:
        self.table = table or os.environ["AML_GRANT_TABLE"]
        if client is None:
            import boto3

            client = boto3.client("dynamodb")
        self.client = client

    def get(self, grant_id: str) -> dict[str, Any] | None:
        item = self.client.get_item(TableName=self.table, Key={"grant_id": {"S": grant_id}}, ConsistentRead=True)
        if "grant" not in item.get("Item", {}):
            return None  # no such item, or a run claim that shares the table (decision 0081)
        grant: dict[str, Any] = json.loads(item["Item"]["grant"]["S"])
        return grant


def tool_name(context: Any) -> str:
    custom = getattr(getattr(context, "client_context", None), "custom", None) or {}
    return str(custom.get("bedrockAgentCoreToolName", "")).split(SEPARATOR)[-1]


def handle(
    event: dict[str, Any], name: str, grants: GrantStore, gateway_kwargs: dict[str, Any], now: float | None = None
) -> dict[str, Any]:
    args = dict(event)
    grant_id = args.pop("_run", None)
    grant = grants.get(grant_id) if isinstance(grant_id, str) else None
    if grant is None or grant["expires_at"] < (now or time.time()):
        print(json.dumps({"tool": name, "outcome": "no_grant", "alarm": True}))  # noqa: T201 - goes to CloudWatch
        return {"ok": False, "error": "denied_by_policy", "detail": "no live grant for this run"}
    if grant.get("caller") not in AGENT_TOOLS:
        # This door is for agents only: a grant naming the workflow (or anyone else) never opens its tools here.
        print(json.dumps({"tool": name, "outcome": "not_an_agent_grant", "alarm": True}))  # noqa: T201
        return {"ok": False, "error": "denied_by_policy", "detail": "the grant isn't an agent's"}
    scope = Scope(
        grant["alert_id"],
        grant["analyst_id"],
        grant["trace_id"],
        frozenset(grant["customers"]),
        frozenset(grant["accounts"]),
    )
    gw = ToolGateway(
        grant["caller"], scope, as_of=grant["as_of"], audit=lambda r: print(json.dumps(r)), **gateway_kwargs
    )  # noqa: T201
    return gw.call(name, args)


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    kb = BedrockKnowledgeBase() if os.environ.get("AML_KNOWLEDGE_BASE_ID") else None
    return handle(event, tool_name(context), DynamoGrantStore(), {"transport": HttpTransport(), "kb": kb})
