"""Evaluates the Cedar policy in policies/cedar/. The tools Lambda checks it on every call, behind
AgentCore Policy at the Gateway (infra/gateway-policies.json), so neither layer alone decides (decision 0073)."""

import os
from functools import cache
from pathlib import Path

import cedarpy

AGENTS = {"triage", "diligence", "transactions", "screening", "drafter", "checker"}


def policy_dir() -> Path:
    if env := os.environ.get("AML_POLICY_DIR"):
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / "policies" / "cedar").is_dir():
            return parent / "policies" / "cedar"
    raise FileNotFoundError("policies/cedar not found; set AML_POLICY_DIR")


@cache
def policies() -> str:
    return "\n".join(p.read_text() for p in sorted(policy_dir().glob("*.cedar")))


def principal(caller: str) -> str:
    return f'Agent::"{caller}"' if caller in AGENTS else f'Workflow::"{caller}"'


def allowed(caller: str, tool: str, alert_id: str, *, in_scope: bool, analyst: str | None, trace_id: str) -> bool:
    request = {
        "principal": principal(caller),
        "action": f'Action::"{tool}"',
        "resource": f'Alert::"{alert_id}"',
        "context": {"in_scope": in_scope, "analyst": analyst or "", "trace_id": trace_id},
    }
    return bool(cedarpy.is_authorized(request, policies(), []).allowed)
