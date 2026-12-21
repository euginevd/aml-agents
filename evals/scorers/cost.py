"""Code: tokens and minutes per alert from the run, against the limits in Technology 13."""

from typing import Any

from scorers import Score


def score(label: dict[str, Any], package: dict[str, Any], limits: dict[str, float]) -> Score:
    usage = package.get("usage") or {}
    tokens, seconds = usage.get("tokens", 0), usage.get("seconds", 0.0)
    reasons = []
    if tokens > limits["tokens_per_alert"]:
        reasons.append(f"{tokens} tokens, over {limits['tokens_per_alert']:.0f}")
    if seconds > limits["minutes_per_alert"] * 60:
        reasons.append(f"{seconds:.0f} seconds, over {limits['minutes_per_alert']:.0f} minutes")
    return Score("cost", tokens / limits["tokens_per_alert"], not reasons, reasons)
