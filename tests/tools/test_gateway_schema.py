"""infra/gateway-tools.json is what the Gateway's Lambda target publishes: agent tools only, each with `_run`."""

from aml_tools import gateway_schema
from aml_tools.tools import AGENT_TOOLS, WORKFLOW_TOOLS


def test_file_is_up_to_date() -> None:
    assert gateway_schema.main(["--check"]) == 0


def test_agent_tools_only_each_with_a_grant() -> None:
    tools = gateway_schema.gateway_tools()
    names = {t["name"] for t in tools}
    assert names == {t for ts in AGENT_TOOLS.values() for t in ts}
    assert not names & set(WORKFLOW_TOOLS), "workflow tools never go on the Gateway"
    for t in tools:
        assert "_run" in t["inputSchema"]["required"]
        assert t["inputSchema"]["additionalProperties"] is False
