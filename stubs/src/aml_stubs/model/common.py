"""Reading the conversation the way a model would."""

import json
import re
from dataclasses import dataclass, field
from typing import Any

FENCE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)


@dataclass
class Turn:
    text: str | None = None
    calls: list[tuple[str, dict[str, Any]]] = field(default_factory=list)


def answer(doc: dict[str, Any]) -> Turn:
    return Turn(text="```json\n" + json.dumps(doc, indent=1) + "\n```")


def _texts(message: dict[str, Any]) -> list[str]:
    return [c["text"] for c in message.get("content", []) if "text" in c]


def task(messages: list[dict[str, Any]]) -> dict[str, Any]:
    """The JSON payload in the first user message."""
    for m in messages:
        if m["role"] == "user":
            for t in _texts(m):
                if found := FENCE.search(t):
                    doc: dict[str, Any] = json.loads(found.group(1))
                    return doc
    raise ValueError("no task in the conversation")


def last_user_text(messages: list[dict[str, Any]]) -> str:
    for m in reversed(messages):
        if m["role"] == "user" and _texts(m):
            return " ".join(_texts(m))
        if m["role"] == "user":
            return ""
    return ""


def tool_results(messages: list[dict[str, Any]]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    """(tool, args, result envelope) for every call so far, in order."""
    uses: dict[str, tuple[str, dict[str, Any]]] = {}
    out = []
    for m in messages:
        for c in m.get("content", []):
            if "toolUse" in c:
                uses[c["toolUse"]["toolUseId"]] = (c["toolUse"]["name"], dict(c["toolUse"].get("input") or {}))
            if "toolResult" in c:
                r = c["toolResult"]
                name, args = uses.get(r["toolUseId"], ("?", {}))
                body: dict[str, Any] = {}
                for part in r.get("content", []):
                    if "json" in part:
                        body = part["json"]
                    elif "text" in part:
                        try:
                            body = json.loads(part["text"])
                        except ValueError:
                            body = {"ok": False, "error": "text", "detail": part["text"]}
                out.append((name, args, body))
    return out


def wants_final(messages: list[dict[str, Any]]) -> bool:
    return "Don't call any more tools" in last_user_text(messages)


def money(x: float) -> str:
    return f"${x:,.2f}"


def strong(claim: str) -> bool:
    """A list match worth escalating: date of birth matches, or a sanctions entry in the same country."""
    return "date of birth check: match" in claim or ("sanctions list" in claim and "country check: match" in claim)
