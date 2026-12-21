"""Checker: code matches every fact and citation, then one model call judges completeness, tipping-off risk and
consistency. Uses a different model from the Drafter, so it isn't marking its own work (spec Application 3)."""

from typing import Any

from aml_runtime.config import load
from aml_runtime.runner import Usage, single_call
from strands.models.model import Model

from aml_agent_checker import checks as code_checks

CONFIG = load("checker")
MODEL_CHECKS = {"completeness", "tipping_off", "consistency"}


def run(
    draft: dict[str, Any],
    findings: list[dict[str, Any]],
    plan: dict[str, Any],
    source_checks: dict[str, dict[str, Any]],
    model: Model,
    model_id: str | None = None,
) -> tuple[dict[str, Any], Usage]:
    by_id = {f["id"]: f for doc in findings for f in doc["findings"]}
    code = code_checks.run(draft, by_id, source_checks)
    payload = {"draft": draft, "findings": findings, "plan": plan, "code_checks": code}

    def finish(raw: dict[str, Any]) -> dict[str, Any]:
        model_part = [
            {k: c[k] for k in ("check", "passed", "sentence", "reason") if k in c} | {"by": "model"}
            for c in raw.get("checks", [])
        ]
        every = code + model_part
        return {
            "schema": "verdict.v1",
            "alert_id": draft["alert_id"],
            "attempt": draft["attempt"],
            "result": "pass" if all(c["passed"] for c in every) else "fail",
            "checks": every,
            "produced_by": CONFIG.produced_by(model_id),
        }

    def check(doc: dict[str, Any]) -> list[str]:
        got = {c["check"] for c in doc["checks"] if c.get("by") == "model"}
        return [f"give a {name} check" for name in sorted(MODEL_CHECKS - got)] + [
            f"{c['check']} isn't yours to judge"
            for c in doc["checks"]
            if c.get("by") == "model" and c["check"] not in MODEL_CHECKS
        ]

    return single_call(CONFIG, model, "Check this draft.", payload, finish, check)
