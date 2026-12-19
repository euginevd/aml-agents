"""infra/gateway-policies.json: the Gateway's own Cedar layer lets each agent role call only its tools, with a grant."""

import re

import cedarpy
import pytest
from aml_tools import gateway_policy, gateway_schema, policy
from aml_tools.tools import AGENT_TOOLS

ACCOUNT = "222222222222"
GATEWAY = f"arn:aws:bedrock-agentcore:ap-southeast-2:{ACCOUNT}:gateway/amla-dev-syd-tools-abc123def4"
OTHER_GATEWAY = f"arn:aws:bedrock-agentcore:ap-southeast-2:{ACCOUNT}:gateway/someone-else"
ON_GATEWAY = sorted(t["name"] for t in gateway_schema.gateway_tools())


def rendered() -> str:
    # The same three replacements infra/gateway_policy.tf makes.
    fill = {"{{account_id}}": ACCOUNT, "{{name}}": "amla-dev", "{{gateway_arn}}": GATEWAY}
    out = []
    for p in gateway_policy.gateway_policies():
        statement = p["statement"]
        for k, v in fill.items():
            statement = statement.replace(k, v)
        out.append(statement)
    return "\n".join(out)


def allowed(agent: str, tool: str, *, grant: bool = True, gateway: str = GATEWAY, env: str = "dev") -> bool:
    request = {
        "principal": f'AgentCore::IamEntity::"arn:aws:sts::{ACCOUNT}:assumed-role/amla-{env}-agent-{agent}"',
        "action": f'AgentCore::Action::"tools___{tool}"',
        "resource": f'AgentCore::Gateway::"{gateway}"',
        "context": {"input": {"_run": "0" * 32} if grant else {}},
    }
    return bool(cedarpy.is_authorized(request, rendered(), []).allowed)


def test_file_is_up_to_date() -> None:
    assert gateway_policy.main(["--check"]) == 0


def test_every_placeholder_is_one_terraform_fills() -> None:
    for p in gateway_policy.gateway_policies():
        assert set(re.findall(r"\{\{(\w+)\}\}", p["statement"])) == {"account_id", "name", "gateway_arn"}
        assert re.fullmatch(r"[a-z]+_tools", p["name"])


def test_policies_parse() -> None:
    assert cedarpy.format_policies(rendered())


@pytest.mark.parametrize("agent", sorted(AGENT_TOOLS))
@pytest.mark.parametrize("tool", ON_GATEWAY)
def test_each_agent_role_only_its_own_tools(agent: str, tool: str) -> None:
    assert allowed(agent, tool) is (tool in AGENT_TOOLS[agent])


@pytest.mark.parametrize("agent", [a for a, t in AGENT_TOOLS.items() if t])
def test_no_call_without_a_run_grant(agent: str) -> None:
    for tool in AGENT_TOOLS[agent]:
        assert not allowed(agent, tool, grant=False)


def test_only_this_gateway_and_environment() -> None:
    assert not allowed("diligence", "customer_lookup", gateway=OTHER_GATEWAY)
    assert not allowed("diligence", "customer_lookup", env="prod")


def test_both_layers_permit_the_same_tools() -> None:
    for agent, tools in AGENT_TOOLS.items():
        for tool in ON_GATEWAY:
            lambda_layer = policy.allowed(agent, tool, "ALT-000001", in_scope=True, analyst="ANL-0001", trace_id="t")
            assert allowed(agent, tool) is lambda_layer is (tool in tools)
