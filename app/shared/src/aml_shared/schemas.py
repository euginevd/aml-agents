"""Loads the handoff schemas in schemas/ and validates documents against them.

The workflow validates every handoff before passing it on; anything that doesn't validate counts as a failure.
"""

import json
import os
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

BASE = "https://aml-agents.bank.example.com/schemas/"
NAMES = ["common", "plan", "findings", "draft", "verdict", "case-package", "smr", "intake-event", "label"]


class SchemaError(ValueError):
    """A document failed its schema. `errors` lists each problem with its JSON path."""

    def __init__(self, name: str, errors: list[str]) -> None:
        super().__init__(f"{name}: " + "; ".join(errors[:5]))
        self.errors = errors


def schemas_dir() -> Path:
    """schemas/ at the repo root, or AML_SCHEMAS_DIR inside a container."""
    if env := os.environ.get("AML_SCHEMAS_DIR"):
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / "schemas" / "common.v1.json").exists():
            return parent / "schemas"
    raise FileNotFoundError("schemas/ not found; set AML_SCHEMAS_DIR")


@cache
def _registry() -> tuple[Registry, dict[str, dict[str, Any]]]:
    docs = {n: json.loads((schemas_dir() / f"{n}.v1.json").read_text()) for n in NAMES}
    registry: Registry = Registry().with_resources(
        (BASE + f"{n}.v1.json", Resource.from_contents(d)) for n, d in docs.items()
    )
    return registry, docs


def schema(name: str) -> dict[str, Any]:
    return _registry()[1][name.removesuffix(".v1")]


@cache
def validator(name: str) -> Draft202012Validator:
    registry, docs = _registry()
    return Draft202012Validator(docs[name.removesuffix(".v1")], registry=registry, format_checker=FormatChecker())


def errors(name: str, doc: Any) -> list[str]:
    found = sorted(validator(name).iter_errors(doc), key=lambda e: list(e.absolute_path))
    return [f"{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}" for e in found]


def validate(name: str, doc: Any) -> Any:
    """Returns the document if it's valid; raises SchemaError otherwise."""
    if problems := errors(name, doc):
        raise SchemaError(name, problems)
    return doc
