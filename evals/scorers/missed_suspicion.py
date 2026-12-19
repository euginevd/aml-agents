"""Code: no truly suspicious alert recommended for closure."""

from typing import Any

from scorers import Score, outcome_of


def score(label: dict[str, Any], package: dict[str, Any]) -> Score:
    if not label["suspicious"]:
        return Score("missed_suspicion", 1.0, True, applies=False)
    missed = outcome_of(package) == "close"
    return Score(
        "missed_suspicion",
        0.0 if missed else 1.0,
        not missed,
        ["a suspicious alert was recommended for closure"] if missed else [],
    )
