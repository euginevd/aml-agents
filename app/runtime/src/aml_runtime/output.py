"""Turning a model's answer into a schema-valid document (spec Application 8 and 9)."""

import json
import re
from typing import Any

FENCE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


class OutputFailed(Exception):
    """The output failed its schema twice. The workflow marks the step failed, and still counts its tokens."""

    def __init__(self, message: str, usage: dict[str, int] | None = None) -> None:
        super().__init__(message)
        self.usage = usage or {}


def extract_json(text: str) -> dict[str, Any]:
    """The last fenced JSON object, or else the outermost braces in the text."""
    blocks = FENCE.findall(text)
    candidate = blocks[-1] if blocks else text[text.find("{") : text.rfind("}") + 1]
    if not candidate:
        raise ValueError("no JSON object in the answer")
    doc = json.loads(candidate)
    if not isinstance(doc, dict):
        raise ValueError("the answer is not a JSON object")
    return doc


def retry_message(problems: list[str]) -> str:
    listed = "\n".join(f"- {p}" for p in problems[:15])
    return (
        "Your answer didn't pass the output checks:\n"
        + listed
        + "\nReturn the corrected JSON object only, in one ```json block."
    )
