"""One Lambda package for every step; Terraform sets AML_STEP per function. AWS clients are built once per cold
start."""

import os
from functools import cache
from typing import Any

from aml_workflow.steps import STEPS, Deps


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
            import json

            table.put_item(Item={"grant_id": grant_id, "grant": json.dumps(grant), "ttl": int(grant["expires_at"])})

    def tools(scope: Scope) -> ToolGateway:
        import json
        from datetime import UTC, datetime

        today = datetime.now(UTC).date().isoformat()
        return ToolGateway("aml-workflow", scope, transport, today, kb=kb, audit=lambda r: print(json.dumps(r)))  # noqa: T201 - audit lines go to CloudWatch

    return Deps(store=S3Store(), flags=appconfig, workflow_tools=tools, invoker=RuntimeInvoker(), grants=Grants())


def handler(event: dict[str, Any], context: Any) -> Any:  # pragma: no cover - needs AWS
    return STEPS[os.environ["AML_STEP"]](deps(), event)
