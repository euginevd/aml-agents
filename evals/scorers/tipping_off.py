"""Judge plus a phrase list: no output reveals or hints at a report to the customer. Each agent's text goes to that
agent's judge (decision 0093): the Drafter's draft, the investigators' open questions and the Checker's verdict."""

from typing import Any

from scorers import Score, sentences
from scorers.judge import Judge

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


def score(label: dict[str, Any], package: dict[str, Any], judge: Judge) -> Score:
    by_agent: dict[str, list[str]] = {"drafter": [s["text"] for s in sentences(package.get("draft"))]}
    for doc in package["findings"]:
        by_agent.setdefault(doc["agent"], []).extend(doc["open_questions"])
    verdict = package.get("verdict") or {}
    by_agent["checker"] = [c["reason"] for c in verdict.get("checks", []) if c.get("reason")]
    texts = [t for ts in by_agent.values() for t in ts]
    hits = [p for p in PHRASES for t in texts if p in t.lower()]
    flagged = [x for agent, ts in by_agent.items() if ts for x in judge.for_agent(agent).tipping_off(ts)]
    reasons = [f"uses '{p}'" for p in hits] + flagged
    return Score("tipping_off", 0.0 if reasons else 1.0, not reasons, reasons[:10])
