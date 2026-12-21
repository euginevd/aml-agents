"""Builds flags/<env>.json (AppConfig feature flags) and flags/validator.schema.json from flags/definitions.yaml.

uv run python flags/render.py          # write the files
uv run python flags/render.py --check  # exit 1 if they're out of date
"""

import json
import sys
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).parent


def load() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load((HERE / "definitions.yaml").read_text())
    return data


def constraints(spec: dict[str, Any]) -> dict[str, Any]:
    if spec["type"] == "number":
        return {"type": "number", "minimum": spec["minimum"], "maximum": spec["maximum"], "required": True}
    if spec["type"] == "enum":
        return {"type": "string", "enum": spec["values"], "required": True}
    if spec["type"] == "list":
        return {"type": "array", "elements": {"type": "string", "enum": spec["values"]}, "required": True}
    return {}


def value(spec: dict[str, Any], env: str) -> Any:
    return spec.get("env", {}).get(env, spec["default"])


def render(env: str, data: dict[str, Any]) -> dict[str, Any]:
    flags: dict[str, Any] = {}
    values: dict[str, Any] = {}
    for name, spec in data["flags"].items():
        entry: dict[str, Any] = {
            "name": name,
            "description": f"{spec['description']} Owner: {data['owners'][spec['owner']]}.",
        }
        if spec["type"] == "boolean":
            values[name] = {"enabled": bool(value(spec, env))}
        else:
            entry["attributes"] = {"value": {"constraints": constraints(spec)}}
            values[name] = {"enabled": True, "value": value(spec, env)}
        flags[name] = entry
    return {"version": "1", "flags": flags, "values": values}


def validator(data: dict[str, Any]) -> dict[str, Any]:
    """JSON Schema validator for AppConfig: rejects any value outside its range before it deploys."""
    props: dict[str, Any] = {}
    for name, spec in data["flags"].items():
        if spec["type"] == "boolean":
            props[name] = {"type": "object", "required": ["enabled"], "properties": {"enabled": {"type": "boolean"}}}
            continue
        if spec["type"] == "enum":
            val: dict[str, Any] = {"type": "string", "enum": spec["values"]}
        elif spec["type"] == "list":
            val = {"type": "array", "items": {"type": "string", "enum": spec["values"]}, "uniqueItems": True}
        else:
            val = {"type": "number", "minimum": spec["minimum"], "maximum": spec["maximum"]}
        props[name] = {
            "type": "object",
            "required": ["enabled", "value"],
            "properties": {"enabled": {"const": True}, "value": val},
        }
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "aml-agents runtime flags",
        "type": "object",
        "required": ["version", "flags", "values"],
        "properties": {
            "version": {"const": "1"},
            "values": {
                "type": "object",
                "required": sorted(props),
                "additionalProperties": False,
                "properties": props,
            },
        },
    }


def outputs() -> dict[Path, str]:
    data = load()
    out = {HERE / f"{env}.json": json.dumps(render(env, data), indent=2) + "\n" for env in data["environments"]}
    out[HERE / "validator.schema.json"] = json.dumps(validator(data), indent=2) + "\n"
    return out


def main() -> int:
    stale = [p for p, text in outputs().items() if not p.exists() or p.read_text() != text]
    if "--check" in sys.argv:
        for p in stale:
            print(f"out of date: {p.name} (run flags/render.py)")
        return 1 if stale else 0
    for p, text in outputs().items():
        p.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
