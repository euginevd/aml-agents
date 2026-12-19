"""Transactions: an investigator, an agent with tools that loops until its checks are covered (spec Agents 2 and 3)."""

from typing import Any

from aml_runtime.config import load
from aml_runtime.runner import ToolLog, ToolPort, Usage, investigate
from strands.models.model import Model

CONFIG = load("transactions")


def run(
    task: dict[str, Any], tools: ToolPort, model: Model, tokens_used: int = 0, model_id: str | None = None
) -> tuple[dict[str, Any], Usage, ToolLog]:
    """One round. `task` holds the alert, this agent's plan checks, the scope, what's new this round and the round
    number; `tools` is the gateway, acting for the assigned analyst within the run's scope."""
    return investigate(CONFIG, model, tools, task, tokens_used=tokens_used, model_id=model_id)
