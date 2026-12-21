"""Runtime flags: rendered files are current, every environment passes the validator, and bad values fail."""

import copy
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[2]
FLAGS = ROOT / "flags"
ENVS = ["dev", "test", "prod"]


def load(name: str) -> dict[str, Any]:
    doc: dict[str, Any] = json.loads((FLAGS / name).read_text())
    return doc


def test_rendered_files_are_current() -> None:
    run = subprocess.run([sys.executable, str(FLAGS / "render.py"), "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout


@pytest.mark.parametrize("env", ENVS)
def test_environment_passes_validator(env: str) -> None:
    assert list(Draft7Validator(load("validator.schema.json")).iter_errors(load(f"{env}.json"))) == []


BAD = [
    ("tokens_per_alert", 0),
    ("checker_retries", 5),
    ("investigation_rounds", 4),
    ("rollout_stage", "live"),
]


@pytest.mark.parametrize(("flag", "value"), BAD)
def test_out_of_range_value_fails(flag: str, value: Any) -> None:
    doc = copy.deepcopy(load("prod.json"))
    doc["values"][flag]["value"] = value
    assert list(Draft7Validator(load("validator.schema.json")).iter_errors(doc))


def test_missing_flag_fails() -> None:
    doc = copy.deepcopy(load("prod.json"))
    del doc["values"]["agents_enabled"]
    assert list(Draft7Validator(load("validator.schema.json")).iter_errors(doc))


def test_kill_switch_defaults_on_and_prod_starts_in_shadow_with_structuring_only() -> None:
    prod = load("prod.json")["values"]
    assert prod["agents_enabled"]["enabled"] is True
    assert prod["rollout_stage"]["value"] == "shadow"
    on = [k for k, v in prod.items() if k.startswith("alert_type_") and v["enabled"]]
    assert on == ["alert_type_structuring_enabled"]


def test_spec_limits_are_the_defaults() -> None:
    v = load("dev.json")["values"]
    assert (v["investigation_rounds"]["value"], v["tool_calls_per_round"]["value"]) == (3, 15)
    assert (v["tokens_per_agent"]["value"], v["tokens_per_alert"]["value"]) == (60000, 250000)
    assert (v["minutes_per_alert"]["value"], v["checker_retries"]["value"]) == (15, 2)


def test_business_lines_and_haiku_closures_match_the_pilot() -> None:
    """Prod pilots retail only with Haiku closures; dev and test work every line on assisted (decisions 0094, 0095)."""
    prod, dev, test = (load(f"{e}.json")["values"] for e in ENVS[::-1])
    assert prod["business_lines"]["value"] == ["retail"] and prod["haiku_closures"]["enabled"] is True
    for env in (dev, test):
        assert env["business_lines"]["value"] == ["retail", "business", "wealth"]
        assert env["haiku_closures"]["enabled"] is False
        assert env["rollout_stage"]["value"] == "assisted"


def test_business_lines_uses_appconfigs_array_constraint() -> None:
    c = load("prod.json")["flags"]["business_lines"]["attributes"]["value"]["constraints"]
    assert c == {
        "type": "array",
        "elements": {"type": "string", "enum": ["retail", "business", "wealth"]},
        "required": True,
    }


@pytest.mark.parametrize("value", [["retail", "investment"], ["retail", "retail"], "retail"])
def test_bad_business_lines_fail(value: Any) -> None:
    doc = copy.deepcopy(load("prod.json"))
    doc["values"]["business_lines"]["value"] = value
    assert list(Draft7Validator(load("validator.schema.json")).iter_errors(doc))


def test_flags_helpers_read_lines_and_closures() -> None:
    from aml_workflow.flags import Flags

    prod = Flags(load("prod.json")["values"])
    assert prod.business_line_on("retail") and not prod.business_line_on("business") and prod.haiku_closures()
    old = Flags({"agents_enabled": {"enabled": True}})
    assert old.business_line_on("wealth") and not old.haiku_closures()
