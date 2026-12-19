"""Code: the recommended outcome equals the label. An alert with no draft counts as a miss."""

from typing import Any

from scorers import Score, outcome_of


def score(label: dict[str, Any], package: dict[str, Any]) -> Score:
    got = outcome_of(package)
    ok = got == label["outcome"]
    return Score("outcome", 1.0 if ok else 0.0, ok, [] if ok else [f"recommended {got}, label is {label['outcome']}"])
