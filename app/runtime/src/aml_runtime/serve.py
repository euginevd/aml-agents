"""One entrypoint for every agent: the AgentCore Runtime container calls `dispatch` with the workflow's payload,
and the local runner calls it in process. Payload: {"agent", "input", "grant_id", "tokens_used", "token_budget",
"model"}, where "model" is "closure" for the Drafter's closure model (decision 0095); answer: {"output", "usage"} or
{"error", "detail"}, with "usage" too when the output failed its checks."""

import importlib
import os
from typing import Any

from strands.models.model import Model

from aml_runtime.models import make_model
from aml_runtime.output import OutputFailed
from aml_runtime.runner import TOKEN_BUDGET, ToolPort

INVESTIGATORS = {"diligence", "transactions", "screening"}
UNAVAILABLE = (
    "ThrottlingException",
    "ServiceUnavailableException",
    "ModelNotReadyException",
    "ModelTimeoutException",
    "InternalServerException",
    "ModelUnavailable",
)


def dispatch(
    payload: dict[str, Any], model: Model, tools: ToolPort | None = None, model_id: str | None = None
) -> dict[str, Any]:
    name = payload["agent"]
    agent = importlib.import_module(f"aml_agent_{name}")
    inp = payload["input"]
    budget = payload.get("token_budget")
    reset = TOKEN_BUDGET.set(int(budget) if budget is not None else None)
    try:
        if name == "triage":
            doc, usage = agent.run(inp["alert"], inp["customer"], inp["guidance"], model, model_id)
        elif name in INVESTIGATORS:
            if tools is None:
                raise ValueError("an investigator needs its tools")
            doc, usage, _log = agent.run(inp["task"], tools, model, int(payload.get("tokens_used", 0)), model_id)
        elif name == "drafter":
            doc, usage = agent.run(
                inp["alert_id"],
                inp["plan"],
                inp["findings"],
                inp["guidance"],
                model,
                inp.get("attempt", 1),
                inp.get("feedback"),
                model_id,
            )
        elif name == "checker":
            doc, usage = agent.run(inp["draft"], inp["findings"], inp["plan"], inp["source_checks"], model, model_id)
        else:
            raise ValueError(f"no agent called {name}")
    except OutputFailed as e:
        return {"error": "output_failed", "detail": str(e)[:500], "usage": e.usage}
    except Exception as e:
        if any(u in type(e).__name__ or u in str(e) for u in UNAVAILABLE):
            return {"error": "model_unavailable", "detail": str(e)[:500]}
        raise
    finally:
        TOKEN_BUDGET.reset(reset)
    return {"output": doc, "usage": usage.as_dict()}


def main() -> None:  # pragma: no cover - runs inside the AgentCore Runtime container
    """Entrypoint of every agent image. AML_AGENT names the agent the image holds."""
    from bedrock_agentcore.runtime import BedrockAgentCoreApp

    from aml_runtime.config import load
    from aml_runtime.gateway import GatewayToolPort

    app = BedrockAgentCoreApp()
    cfg = load(os.environ["AML_AGENT"])

    @app.entrypoint
    def invoke(payload: dict[str, Any]) -> dict[str, Any]:
        if payload.get("agent") != cfg.name:
            return {"error": "wrong_agent", "detail": f"this runtime holds {cfg.name}"}
        tools = GatewayToolPort(payload["grant_id"]) if cfg.tools else None
        closure = payload.get("model") == "closure" and cfg.closure_model is not None
        model_id = str(cfg.closure_model["id"]) if closure and cfg.closure_model else cfg.model_id
        return dispatch(payload, make_model(cfg, closure=closure), tools, os.environ.get("AML_MODEL_ID", model_id))

    app.run()


if __name__ == "__main__":  # pragma: no cover
    main()
