"""The tool schema the AgentCore Gateway's Lambda target publishes (infra/gateway-tools.json).

Only the tools an agent may be given are listed; the workflow's own tools run inside its Lambdas and are never on
the Gateway. Each schema gains a `_run` property: the run grant ID the harness adds outside the model (decision
0049). The model never sees it, because the harness strips it from what it shows the agent.

    uv run python -m aml_tools.gateway_schema          # write the file
    uv run python -m aml_tools.gateway_schema --check  # exit 1 if it's out of date
"""

import json
import sys
from pathlib import Path
from typing import Any

from aml_tools.tools import AGENT_TOOLS, TOOLS

RUN = {"type": "string", "pattern": "^[0-9a-f]{32}$", "description": "Run grant ID, added by the harness."}


def gateway_tools() -> list[dict[str, Any]]:
    names = sorted({t for tools in AGENT_TOOLS.values() for t in tools})
    out = []
    for name in names:
        spec = TOOLS[name].mcp()
        schema = dict(spec["inputSchema"])
        schema["properties"] = dict(schema["properties"]) | {"_run": RUN}
        schema["required"] = [*schema["required"], "_run"]
        out.append({"name": spec["name"], "description": spec["description"], "inputSchema": schema})
    return out


def path() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "infra").is_dir() and (parent / "app").is_dir():
            return parent / "infra" / "gateway-tools.json"
    raise FileNotFoundError("repo root not found")


def main(argv: list[str] | None = None) -> int:
    text = json.dumps(gateway_tools(), indent=2) + "\n"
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
