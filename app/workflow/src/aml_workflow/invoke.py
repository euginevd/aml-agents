"""How a step reaches an agent: AgentCore Runtime in AWS, or in process locally. Both send the same payload to
`aml_runtime.serve.dispatch`."""

import json
import os
from collections.abc import Callable
from typing import Any, Protocol

from aml_runtime.serve import dispatch
from aml_tools.scope import Scope
from strands.models.model import Model


class ModelUnavailable(Exception):
    """Bedrock or AgentCore didn't answer. The workflow retries within the alert's time budget, then goes manual."""


class AgentOutputFailed(Exception):
    """The agent's output failed its checks twice. `usage` is what it spent trying."""

    def __init__(self, message: str, usage: dict[str, int] | None = None) -> None:
        super().__init__(message)
        self.usage = usage or {}


class AgentInvoker(Protocol):
    def __call__(self, payload: dict[str, Any], scope: Scope | None) -> dict[str, Any]: ...


def answer(result: dict[str, Any]) -> dict[str, Any]:
    if result.get("error") == "model_unavailable":
        raise ModelUnavailable(result.get("detail", ""))
    if result.get("error"):
        raise AgentOutputFailed(f"{result['error']}: {result.get('detail', '')}", result.get("usage"))
    return result


class LocalInvoker:
    """Runs agents in process with a model from `model_for` and tools from `tools_for` (the gateway)."""

    def __init__(
        self, model_for: Callable[[str], Model], tools_for: Callable[[str, Scope], Any], model_id: str | None = None
    ) -> None:
        self.model_for = model_for
        self.tools_for = tools_for
        self.model_id = model_id

    def __call__(self, payload: dict[str, Any], scope: Scope | None) -> dict[str, Any]:
        name = payload["agent"]
        tools = self.tools_for(name, scope) if scope is not None else None
        return answer(dispatch(payload, self.model_for(name), tools, self.model_id))


# Below the step Lambda's 900 seconds (infra/workflow.tf), so a slow agent ends as a caught error, not a dead Lambda.
READ_TIMEOUT_SECONDS = 840
UNAVAILABLE = {"ThrottlingException", "InternalServerException", "ServiceUnavailableException"}


class RuntimeInvoker:
    """InvokeAgentRuntime on the agent's own runtime (AML_RUNTIME_ARN_<AGENT>), one session per alert and agent."""

    def __init__(self, client: Any = None) -> None:
        import boto3
        from botocore.config import Config

        # One attempt: a resend would start the agent again while the first is still working. The state machine retries.
        config = Config(connect_timeout=10, read_timeout=READ_TIMEOUT_SECONDS, retries={"total_max_attempts": 1})
        self.client = client or boto3.client("bedrock-agentcore", config=config)

    def __call__(self, payload: dict[str, Any], scope: Scope | None) -> dict[str, Any]:
        from botocore.exceptions import ClientError, ConnectTimeoutError, EndpointConnectionError

        name = payload["agent"]
        session = f"{payload.get('trace_id', 'run')}-{name}".ljust(33, "0")
        try:
            res = self.client.invoke_agent_runtime(
                agentRuntimeArn=os.environ[f"AML_RUNTIME_ARN_{name.upper()}"],
                runtimeSessionId=session,
                payload=json.dumps(payload).encode(),
            )
        except ClientError as e:
            if e.response.get("Error", {}).get("Code") in UNAVAILABLE:
                raise ModelUnavailable(str(e)) from e
            raise
        except (ConnectTimeoutError, EndpointConnectionError) as e:
            raise ModelUnavailable(str(e)) from e
        return answer(json.loads(res["response"].read()))
