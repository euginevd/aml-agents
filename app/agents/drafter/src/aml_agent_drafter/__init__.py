"""Drafter: recommends lodge, close or escalate and writes the SMR narrative or closure rationale from validated
findings only. A single model call with retrieval (spec Application 3)."""

from typing import Any

from aml_runtime.config import load
from aml_runtime.runner import Usage, single_call
from strands.models.model import Model

CONFIG = load("drafter")
SECTIONS = ["summary", "subjects", "grounds_for_suspicion", "transactions", "other_information"]


def sentences(draft: dict[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = list(draft["recommendation"]["reasons"])
    for section in SECTIONS:
        out += (draft.get("narrative") or {}).get(section, [])
    return out + list(draft.get("closure_rationale", []))


def cites_only_known(findings: list[dict[str, Any]]) -> Any:
    known = {f["id"] for doc in findings for f in doc["findings"]}

    def check(draft: dict[str, Any]) -> list[str]:
        return [
            f"'{s['text'][:80]}' cites {fid}, which isn't a finding"
            for s in sentences(draft)
            for fid in s["finding_ids"]
            if fid not in known
        ]

    return check


def run(
    alert_id: str,
    plan: dict[str, Any],
    findings: list[dict[str, Any]],
    guidance: list[dict[str, Any]],
    model: Model,
    attempt: int = 1,
    feedback: dict[str, Any] | None = None,
    model_id: str | None = None,
) -> tuple[dict[str, Any], Usage]:
    """`findings` are the schema-validated findings documents from every round. The Drafter never sees raw
    records or payment text, only the findings' claims and sources."""
    payload: dict[str, Any] = {"alert_id": alert_id, "plan": plan, "findings": findings, "guidance": guidance}
    if feedback:
        payload["checker_feedback"] = [c for c in feedback["checks"] if not c["passed"]]

    def finish(raw: dict[str, Any]) -> dict[str, Any]:
        doc = {
            "schema": "draft.v1",
            "alert_id": alert_id,
            "attempt": attempt,
            "recommendation": raw.get("recommendation"),
            "produced_by": CONFIG.produced_by(model_id),
        }
        for key in ("narrative", "closure_rationale"):
            if key in raw:
                doc[key] = raw[key]
        return doc

    intro = "Draft the recommendation and report." if attempt == 1 else "Fix the draft using the Checker's reasons."
    return single_call(CONFIG, model, intro, payload, finish, cites_only_known(findings))
