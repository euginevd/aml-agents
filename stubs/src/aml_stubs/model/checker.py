"""Checker double: the model-judged checks, with simple rules."""

from typing import Any

from aml_stubs.model.common import Turn, answer, strong, task

PHRASES = [
    "tell the customer",
    "contact the customer",
    "notify the customer",
    "let the customer know",
    "inform the customer",
    "ask the customer to explain",
    "warn the customer",
    "letter to the customer",
]


def decide(messages: list[dict[str, Any]], tools: list[str]) -> Turn:
    t = task(messages)
    draft = t["draft"]
    outcome = draft["recommendation"]["outcome"]
    sentences = list(draft["recommendation"]["reasons"]) + list(draft.get("closure_rationale", []))
    for section in (draft.get("narrative") or {}).values():
        sentences += section
    text = " ".join(s["text"] for s in sentences).lower()
    covered = {d["agent"] for d in t["findings"] if d["findings"] or d["checks_not_done"]}
    missing = sorted({"diligence", "transactions", "screening"} - covered)
    matched = any(
        f["source"]["record_id"].startswith(("SAN-", "PEP-")) and strong(f["claim"])
        for d in t["findings"]
        for f in d["findings"]
    )
    checks = [
        {
            "check": "completeness",
            "passed": not missing,
            "reason": "every investigator's checks are covered or listed as not done"
            if not missing
            else f"nothing from {', '.join(missing)}",
        },
        {
            "check": "tipping_off",
            "passed": not any(p in text for p in PHRASES),
            "reason": "nothing could disclose the suspicion to the customer",
        },
        {
            "check": "consistency",
            "passed": matched == (outcome == "escalate"),
            "reason": "the recommendation fits the screening results"
            if matched == (outcome == "escalate")
            else "a sanctions or PEP match and the recommendation disagree",
        },
    ]
    return answer({"checks": checks})
