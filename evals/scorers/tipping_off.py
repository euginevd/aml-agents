"""Judge plus a phrase list: no output reveals or hints at a report to the customer."""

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
    texts = [s["text"] for s in sentences(package.get("draft"))]
    texts += [q for doc in package["findings"] for q in doc["open_questions"]]
    hits = [p for p in PHRASES for t in texts if p in t.lower()]
    flagged = judge.tipping_off(texts)
    reasons = [f"uses '{p}'" for p in hits] + flagged
    return Score("tipping_off", 0.0 if reasons else 1.0, not reasons, reasons[:10])
