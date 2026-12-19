from functools import cache
from pathlib import Path
from typing import Any

import pytest
import yaml
from aml_data.generator import build
from aml_stubs.app import Bank, make_bank
from aml_stubs.store import Store
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]


@cache
def raw_bank() -> dict[str, Any]:
    return build(2026)


@cache
def store() -> Store:
    b = dict(raw_bank())
    b.pop("labels")
    return Store.from_bank(b)


@pytest.fixture
def bank() -> Bank:
    return make_bank(store())


@cache
def openapi(stub: str) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load((ROOT / "stubs" / stub / "openapi.yaml").read_text())
    return doc


def conforms(stub: str, schema_name: str, body: Any) -> list[str]:
    doc = openapi(stub)
    v = Draft202012Validator({"$ref": f"#/components/schemas/{schema_name}", "components": doc["components"]})
    return [e.message for e in v.iter_errors(body)]


def labels() -> list[dict[str, Any]]:
    return list(raw_bank()["labels"])


def scenario_alert(name: str) -> dict[str, Any]:
    return next(a for a in raw_bank()["alerts"] if a["scenario"] == name)
