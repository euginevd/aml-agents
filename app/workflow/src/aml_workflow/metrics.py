"""Run metrics as CloudWatch embedded metric format (EMF): one JSON log line that CloudWatch turns into metrics, so
the steps need no PutMetricData call. The dashboard and alarms in infra/observability.tf read these."""

import time
from typing import Any

from aml_shared.setup import deployed_hash

NAMESPACE = "aml-agents"


def emf(environment: str, metrics: dict[str, tuple[float, str]], **fields: Any) -> dict[str, Any]:
    return {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [
                {
                    "Namespace": NAMESPACE,
                    "Dimensions": [["environment"]],
                    "Metrics": [{"Name": name, "Unit": unit} for name, (_, unit) in metrics.items()],
                }
            ],
        },
        "environment": environment,
        **{name: value for name, (value, _) in metrics.items()},
        **fields,
    }


AGREES = {"approve": "lodge", "close": "close", "escalate": "escalate"}


def package_saved(environment: str, pkg: dict[str, Any], seconds: float, tokens: int, cap: int) -> dict[str, Any]:
    return emf(
        environment,
        {
            "AlertsReady": (1.0 if pkg["status"] == "ready" else 0.0, "Count"),
            "AlertsNotReady": (0.0 if pkg["status"] == "ready" else 1.0, "Count"),
            "SecondsToAnalyst": (seconds, "Seconds"),
            "TokensPerAlert": (float(tokens), "Count"),
            "TokenCapHits": (1.0 if tokens >= cap else 0.0, "Count"),
        },
        event="package_saved",
        alert_id=pkg["alert_id"],
        trace_id=pkg["trace_id"],
        status=pkg["status"],
    )


def decided(environment: str, alert_id: str, decision: str, recommended: str | None) -> dict[str, Any]:
    agreed = recommended is not None and AGREES.get(decision) == recommended
    return emf(
        environment,
        {
            "Decisions": (1.0, "Count"),
            "DecisionsAgreeing": (1.0 if agreed else 0.0, "Count"),
        },
        event="decision",
        alert_id=alert_id,
        decision=decision,
        recommended=recommended,
    )


def decision_refused(environment: str, alert_id: str, problems: list[str]) -> dict[str, Any]:
    return emf(
        environment,
        {"DecisionsRefused": (1.0, "Count")},
        event="decision_refused",
        alert_id=alert_id,
        problems=problems[:5],
    )


def duplicate_run(environment: str, alert_id: str) -> dict[str, Any]:
    return emf(environment, {"DuplicateRuns": (1.0, "Count")}, event="duplicate_run", alert_id=alert_id)


def setup_checked(environment: str, stamp: dict[str, Any], flags: dict[str, Any], today: str) -> dict[str, Any]:
    """Setup drift (decision 0087): the setup hash as deployed, with the limits AppConfig serves now, against the
    hash in the release record. A limit edited outside a release, or a stamp from another release, is drift. So is a
    release whose conditions have expired (decision 0088): it no longer counts as signed."""
    live = {}
    for name in stamp["limits"].get(environment, {}):
        v = (flags.get(name) or {}).get("value")
        live[name] = float(v) if isinstance(v, int | float) else None
    deployed = deployed_hash(stamp, environment, live)
    expired = bool(stamp.get("expires")) and today > stamp["expires"]
    return emf(
        environment,
        {"SetupDrift": (0.0 if deployed == stamp["released"] and not expired else 1.0, "Count")},
        event="setup_checked",
        deployed_setup_hash=deployed,
        released_setup_hash=stamp["released"],
        conditions_expired=expired,
    )
