"""The Cedar policies AgentCore Policy enforces at the vended Gateway (infra/gateway-policies.json, decision 0073).

These are the first layer: which agent role may call which tool on this gateway, and only with a run grant. The
gateway's engine sees AgentCore's own entities (the caller's IAM role, `<target>___<tool>` actions, the gateway
ARN), not the alert, so scope, the analyst and the grant's contents stay with the second layer, the Cedar check in
the tools Lambda (policies/cedar/). Both are built from the same tool lists in aml_tools.tools.

Terraform fills in the placeholders: {{account_id}}, {{name}} (amla-<env>) and {{gateway_arn}}.

    uv run python -m aml_tools.gateway_policy          # write the file
    uv run python -m aml_tools.gateway_policy --check  # exit 1 if it's out of date
"""

import json
import sys
from pathlib import Path
from typing import Any

from aml_tools.tools import AGENT_TOOLS

TARGET = "tools"
GATEWAY = 'AgentCore::Gateway::"{{gateway_arn}}"'


def role(agent: str) -> str:
    return f'AgentCore::IamEntity::"arn:aws:sts::{{{{account_id}}}}:assumed-role/{{{{name}}}}-agent-{agent}"'


def action(tool: str) -> str:
    return f'AgentCore::Action::"{TARGET}___{tool}"'


def gateway_policies() -> list[dict[str, Any]]:
    out = []
    for agent, tools in sorted(AGENT_TOOLS.items()):
        if not tools:
            continue
        actions = ", ".join(action(t) for t in tools)
        statement = (
            f"permit (\n  principal == {role(agent)},\n  action in [{actions}],\n  resource == {GATEWAY}\n)"
            ' when { context.input has "_run" };'
        )
        out.append(
            {
                "name": f"{agent}_tools",
                "description": f"{agent.capitalize()} may call only its own tools, and only with a run grant",
                "statement": statement,
            }
        )
    return out


def path() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "infra").is_dir() and (parent / "app").is_dir():
            return parent / "infra" / "gateway-policies.json"
    raise FileNotFoundError("repo root not found")


def main(argv: list[str] | None = None) -> int:
    text = json.dumps(gateway_policies(), indent=2) + "\n"
    target = path()
    if "--check" in (argv if argv is not None else sys.argv[1:]):
        if not target.is_file() or target.read_text() != text:
            print(f"{target} is out of date: run `just generate`")  # noqa: T201
            return 1
        return 0
    target.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
