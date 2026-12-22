"""The Cedar policy: each agent may call only its own tools, nobody leaves scope, and no agent ever writes."""

from pathlib import Path

import cedarpy
import pytest
from aml_tools import policy
from aml_tools.tools import AGENT_TOOLS, TOOLS, WORKFLOW_TOOLS

ROOT = Path(__file__).resolve().parents[2]
CALLERS = [*AGENT_TOOLS, "aml-workflow"]


def own(caller: str) -> list[str]:
    return WORKFLOW_TOOLS if caller == "aml-workflow" else AGENT_TOOLS[caller]


def test_policy_validates_against_schema() -> None:
    schema = (ROOT / "policies" / "cedar" / "schema.cedarschema").read_text()
    result = cedarpy.validate_policies(policy.policies(), schema)
    assert result.validation_passed, result.errors


def test_every_tool_has_a_cedar_action() -> None:
    schema = (ROOT / "policies" / "cedar" / "schema.cedarschema").read_text()
    for name in TOOLS:
        assert name in schema, name


@pytest.mark.parametrize("caller", CALLERS)
@pytest.mark.parametrize("tool", sorted(TOOLS))
def test_only_own_tools(caller: str, tool: str) -> None:
    got = policy.allowed(caller, tool, "ALT-000001", in_scope=True, analyst="ANL-0001", trace_id="t")
    assert got is (tool in own(caller))


@pytest.mark.parametrize("caller", CALLERS)
def test_nothing_out_of_scope(caller: str) -> None:
    for tool in own(caller):
        assert not policy.allowed(caller, tool, "ALT-000001", in_scope=False, analyst="ANL-0001", trace_id="t")


@pytest.mark.parametrize("caller", CALLERS)
def test_nothing_without_an_analyst(caller: str) -> None:
    for tool in own(caller):
        assert not policy.allowed(caller, tool, "ALT-000001", in_scope=True, analyst=None, trace_id="t")


@pytest.mark.parametrize("agent", sorted(AGENT_TOOLS))
def test_agents_never_write(agent: str) -> None:
    for tool in ["save_package", "hold_task_token", "close_alert", "open_supervisor_check"]:
        assert not policy.allowed(agent, tool, "ALT-000001", in_scope=True, analyst="ANL-0001", trace_id="t")


def test_single_call_agents_have_no_tools() -> None:
    assert AGENT_TOOLS["triage"] == AGENT_TOOLS["drafter"] == AGENT_TOOLS["checker"] == []


def test_no_tool_lodges_or_approves() -> None:
    for name in TOOLS:
        assert not any(w in name for w in ("lodge", "approve", "decide", "submit")), name
