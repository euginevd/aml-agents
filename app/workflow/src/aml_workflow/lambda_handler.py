"""One Lambda package for every step; Terraform sets AML_STEP per function. AWS clients are built once per cold
start."""

import json
import os
from functools import cache
from typing import Any

from aml_workflow.steps import STEPS, Deps


def claim_item(key: str, owner: str, until: float, now: float) -> dict[str, Any]:
    """The conditional write for a run claim. TTL deletion is lazy, so the condition reads the expiry itself: a lapsed
    claim is free whether or not DynamoDB has removed it yet (decision 0085)."""
    return {
        "Item": {"grant_id": key, "owner": owner, "ttl": int(until)},
        "ConditionExpression": "attribute_not_exists(grant_id) OR #o = :o OR #t <= :now",
        "ExpressionAttributeNames": {"#o": "owner", "#t": "ttl"},
        "ExpressionAttributeValues": {":o": owner, ":now": int(now)},
    }


@cache
def deps() -> Deps:  # pragma: no cover - needs AWS
    import boto3
    from aml_tools.gateway import ToolGateway
    from aml_tools.knowledge import BedrockKnowledgeBase
    from aml_tools.scope import Scope
    from aml_tools.transport import HttpTransport

    from aml_workflow.flags import appconfig
    from aml_workflow.invoke import RuntimeInvoker
    from aml_workflow.store import S3Store

    table = boto3.resource("dynamodb").Table(os.environ["AML_GRANT_TABLE"])
    kb = BedrockKnowledgeBase() if os.environ.get("AML_KNOWLEDGE_BASE_ID") else None
    transport = HttpTransport()

    class Grants:
        def put(self, grant_id: str, grant: dict[str, Any]) -> None:
            table.put_item(Item={"grant_id": grant_id, "grant": json.dumps(grant), "ttl": int(grant["expires_at"])})

        def delete(self, grant_id: str) -> None:
            table.delete_item(Key={"grant_id": grant_id})

    class Claims:
        """Run claims share the grant table under a `run#` key; the tools Lambda ignores items without a grant."""

        def claim(self, key: str, owner: str, until: float, now: float) -> bool:
            try:
                table.put_item(**claim_item(key, owner, until, now))
                return True
            except table.meta.client.exceptions.ConditionalCheckFailedException:
                return False

    def tools(scope: Scope) -> ToolGateway:
        from datetime import UTC, datetime

        today = datetime.now(UTC).date().isoformat()
        return ToolGateway("aml-workflow", scope, transport, today, kb=kb, audit=lambda r: print(json.dumps(r)))  # noqa: T201 - audit lines go to CloudWatch

    def emit(line: dict[str, Any]) -> None:
        print(json.dumps(line))  # noqa: T201 - EMF line, read by CloudWatch

    return Deps(
        store=S3Store(),
        flags=appconfig,
        workflow_tools=tools,
        invoker=RuntimeInvoker(),
        grants=Grants(),
        emit=emit,
        environment=os.environ.get("AML_ENVIRONMENT", "local"),
        claims=Claims(),
        setup=json.loads(os.environ["AML_SETUP"]) if os.environ.get("AML_SETUP") else None,
    )


def handler(event: dict[str, Any], context: Any) -> Any:  # pragma: no cover - needs AWS
    return STEPS[os.environ["AML_STEP"]](deps(), event)
