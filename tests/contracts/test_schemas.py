"""Schema contract tests: the schemas are valid, the examples pass, and the rules the spec relies on hold."""

import json
from pathlib import Path
from typing import Any

import pytest
from aml_shared import schemas
from jsonschema import Draft202012Validator

from tests.contracts import examples as ex

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("path", sorted((ROOT / "schemas").glob("*.json")), ids=lambda p: p.name)
def test_schema_is_valid_2020_12(path: Path) -> None:
    doc = json.loads(path.read_text())
    Draft202012Validator.check_schema(doc)
    assert doc["$id"].endswith(path.name)


@pytest.mark.parametrize("name", list(ex.VALID))
def test_valid_example_passes(name: str) -> None:
    assert schemas.errors(name, ex.VALID[name]()) == []


def test_close_draft_passes() -> None:
    assert schemas.errors("draft", ex.draft("close")) == []


def _drop(key: str) -> Any:
    return lambda d: d.pop(key)


INVALID = [
    ("plan", "investigator without checks", lambda d: d["checks"].__setitem__("screening", [])),
    ("plan", "unknown typology", lambda d: d.__setitem__("typology", "sanctions")),
    ("findings", "claim without a source", lambda d: d["findings"][0].pop("source")),
    ("findings", "source without a value", lambda d: d["findings"][0]["source"].pop("value")),
    ("findings", "round 4", lambda d: d.__setitem__("round", 4)),
    ("findings", "lead without a finding", lambda d: d["leads"][0].pop("from_finding")),
    (
        "draft",
        "factual sentence without a citation",
        lambda d: d["narrative"]["summary"][0].__setitem__("finding_ids", []),
    ),
    ("draft", "lodge without a narrative", _drop("narrative")),
    (
        "draft",
        "lodge with a closure rationale",
        lambda d: d.__setitem__("closure_rationale", d["narrative"]["summary"]),
    ),
    ("draft", "a fourth attempt", lambda d: d.__setitem__("attempt", 4)),
    ("draft", "agents can't close", lambda d: d["recommendation"].__setitem__("outcome", "closed")),
    ("verdict", "pass with a failed check", lambda d: d["checks"][0].__setitem__("passed", False)),
    ("case-package", "ready without a passing verdict", lambda d: d["verdict"].__setitem__("result", "fail")),
    ("case-package", "not ready without a banner", lambda d: d.__setitem__("status", "incomplete")),
    ("case-package", "bad trace ID", lambda d: d.__setitem__("trace_id", "abc")),
    ("smr", "full account number", lambda d: d["subjects"][0].__setitem__("accounts", ["123456789"])),
    ("smr", "no approving analyst", _drop("prepared_by")),
    ("intake-event", "wrong detail type", lambda d: d.__setitem__("detail-type", "alert.created")),
    ("intake-event", "missing deadline", lambda d: d["detail"].pop("deadline_at")),
    ("intake-event", "flag that isn't a boolean", lambda d: d["detail"].__setitem__("terrorism_financing", "yes")),
    ("label", "missing outcome", _drop("outcome")),
]


@pytest.mark.parametrize(("name", "why", "change"), INVALID, ids=[f"{n}: {w}" for n, w, _ in INVALID])
def test_invalid_example_fails(name: str, why: str, change: Any) -> None:
    assert schemas.errors(name, ex.mutate(ex.VALID[name](), change)), why


def test_fail_verdict_needs_a_failed_check() -> None:
    doc = ex.verdict("fail")
    assert schemas.errors("verdict", doc) == []
    doc["checks"][0]["passed"] = True
    assert schemas.errors("verdict", doc)


def test_validate_raises_with_paths() -> None:
    with pytest.raises(schemas.SchemaError) as err:
        schemas.validate("plan", {"schema": "plan.v1"})
    assert any("alert_id" in e for e in err.value.errors)
