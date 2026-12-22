"""Did the analyst have time to read what they accepted? (spec Assurance 5, decision 0100)

The clock runs from when the case system first showed the analyst the package to when they decided. The time is set
against how long the draft and the findings it cites take to read once. An acceptance faster than that goes to a
supervisor. The analyst's decision has already taken effect, so this never blocks, changes or delays it."""

from datetime import datetime
from typing import Any

# Accepting the agents' work. An escalation puts a second person on the alert anyway, and a rejection or a different
# outcome is the analyst disagreeing, so none of those are timed.
ACCEPTS = {"approve": "lodge", "close": "close"}
LIMIT_FLAGS = ("review_words_per_minute", "review_min_seconds")


def words_to_read(pkg: dict[str, Any]) -> int:
    """Words in the draft (reasons, and the narrative or closure rationale) and in the claims it cites."""
    draft = pkg["draft"]
    sentences = [*draft["recommendation"]["reasons"], *draft.get("closure_rationale", [])]
    for section in draft.get("narrative", {}).values():
        sentences += section
    cited = {fid for s in sentences for fid in s["finding_ids"]}
    claims = [f["claim"] for doc in pkg["findings"] for f in doc["findings"] if f["id"] in cited]
    return sum(len(text.split()) for text in [*(s["text"] for s in sentences), *claims])


def seconds_taken(decision: dict[str, Any]) -> float | None:
    """From first opening the package to deciding, both on the case system's clock. None if it can't be known."""
    try:
        opened, decided = (
            datetime.fromisoformat(decision[k].replace("Z", "+00:00")) for k in ("opened_at", "decided_at")
        )
        taken = (decided - opened).total_seconds()
    except (KeyError, AttributeError, TypeError, ValueError):
        return None
    return taken if taken >= 0 else None


def assess(run: dict[str, Any], decision: dict[str, Any], pkg: dict[str, Any] | None) -> dict[str, Any] | None:
    """The review time for the audit record, or None when there's nothing to time. With no usable opening time the
    acceptance counts as too fast: nothing shows the analyst read the draft."""
    if not pkg or not pkg.get("draft") or run["rollout_stage"] == "shadow":
        return None  # in shadow the analyst decides before seeing the draft
    if ACCEPTS.get(decision["decision"]) != pkg["draft"]["recommendation"]["outcome"]:
        return None
    if any(name not in run for name in LIMIT_FLAGS):
        return None  # the run started on a release without this check
    words = words_to_read(pkg)
    needed = max(float(run["review_min_seconds"]), round(60 * words / run["review_words_per_minute"], 1))
    taken = seconds_taken(decision)
    return {
        "seconds_taken": taken,
        "seconds_needed": needed,
        "words": words,
        "too_fast": taken is None or taken < needed,
    }
