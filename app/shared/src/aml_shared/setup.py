"""The setup hash: one fingerprint per release version over everything that shapes the agents' behaviour (decision
0087). Each input is hashed on its own, so a changed hash names what changed:

- agent:<name>: agent.yaml, which pins the model, its settings, the prompt's sha256, tools, limits and guardrail
- tools: the Gateway's tool schemas (infra/gateway-tools.json)
- gateway-policies: the Cedar policies at the Gateway (infra/gateway-policies.json)
- cedar: the Cedar the tools Lambda checks (policies/cedar/)
- guardrail:<name>: each agent's Bedrock Guardrails profile (policies/guardrails/)
- limits: the number flags in flags/definitions.yaml, resolved per environment

The setup hash is sha256 of {"config": <digest of every input but limits>, "limits": <digest of the limits table>},
so the workflow can recompute it at run time from the live limits it reads from AppConfig."""

import json
import tomllib
from pathlib import Path
from typing import Any

import yaml

from aml_shared.hashing import sha256

LIMITS = "limits"


def limits_table(definitions: dict[str, Any]) -> dict[str, dict[str, float]]:
    """Every number flag's value in every environment, as floats so 15 and 15.0 hash the same."""
    return {
        env: {
            name: float(spec.get("env", {}).get(env, spec["default"]))
            for name, spec in sorted(definitions["flags"].items())
            if spec["type"] == "number"
        }
        for env in definitions["environments"]
    }


def version(root: Path) -> str:
    """The release version is the repo's, from pyproject.toml (semantic versioning, as in CHANGELOG.md)."""
    v: str = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
    return v


def _yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text())


def _json(path: Path) -> Any:
    return json.loads(path.read_text())


def inputs(root: Path) -> tuple[dict[str, str], dict[str, dict[str, float]]]:
    """Each input's hash, and the limits table, read from a checkout of the repo."""
    components: dict[str, str] = {}
    for f in sorted((root / "app" / "agents").glob("*/agent.yaml")):
        components[f"agent:{f.parent.name}"] = sha256(_yaml(f))
    components["tools"] = sha256(_json(root / "infra" / "gateway-tools.json"))
    components["gateway-policies"] = sha256(_json(root / "infra" / "gateway-policies.json"))
    cedar = {f.name: f.read_text() for f in sorted((root / "policies" / "cedar").iterdir()) if f.is_file()}
    components["cedar"] = sha256(cedar)
    for f in sorted((root / "policies" / "guardrails").glob("*.yaml")):
        components[f"guardrail:{f.stem}"] = sha256(_yaml(f))
    table = limits_table(_yaml(root / "flags" / "definitions.yaml"))
    components[LIMITS] = sha256(table)
    return components, table


def config_digest(components: dict[str, str]) -> str:
    return sha256({k: v for k, v in components.items() if k != LIMITS})


def setup_hash(config: str, limits: dict[str, dict[str, float]]) -> str:
    return sha256({"config": config, "limits": sha256(limits)})


def compute(root: Path) -> dict[str, Any]:
    """The setup for this checkout: version, hash, each input's hash, and what the workflow needs to check drift."""
    components, table = inputs(root)
    config = config_digest(components)
    return {
        "version": version(root),
        "setup_hash": setup_hash(config, table),
        "components": components,
        "config": config,
        "limits": table,
    }


def stamp(setup: dict[str, Any], released: str) -> dict[str, Any]:
    """What the pipeline stamps on the workflow: the released hash to match, the config digest and the limits. The
    pipeline adds `expires` when the release record's conditions run out (decision 0088)."""
    return {"released": released, "config": setup["config"], "limits": setup["limits"]}


def deployed_hash(stamp: dict[str, Any], environment: str, live: dict[str, float | None]) -> str:
    """The setup hash as deployed: the stamped config with this environment's limits as AppConfig serves them now."""
    limits = {env: dict(values) for env, values in stamp["limits"].items()}
    limits[environment] = {name: live.get(name) for name in limits.get(environment, {})}
    return setup_hash(stamp["config"], limits)
