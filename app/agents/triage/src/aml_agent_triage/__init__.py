"""Triage: names the typology and sets the evidence plan. A single model call with retrieval (spec Application 3)."""

from typing import Any

from aml_runtime.config import load
from aml_runtime.runner import Usage, single_call
from strands.models.model import Model

CONFIG = load("triage")


def run(
    alert: dict[str, Any],
    customer: dict[str, Any],
    guidance: list[dict[str, Any]],
    model: Model,
    model_id: str | None = None,
) -> tuple[dict[str, Any], Usage]:
    """`alert` comes from the read_alert tool (notes quoted), `guidance` from policy_search."""
    payload = {"alert": alert, "customer_summary": customer, "typology_guidance": guidance}

    def finish(raw: dict[str, Any]) -> dict[str, Any]:
        return {
            "schema": "plan.v1",
            "alert_id": alert["alert_id"],
            "typology": raw.get("typology"),
            "assessment": raw.get("assessment"),
            "confidence": raw.get("confidence"),
            "rationale": raw.get("rationale"),
            "checks": raw.get("checks"),
            "produced_by": CONFIG.produced_by(model_id),
        }

    return single_call(CONFIG, model, "Triage this alert.", payload, finish)
