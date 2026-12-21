"""Each stub has a valid OpenAPI file, as Technology 11 asks."""

from pathlib import Path

import pytest
import yaml
from openapi_spec_validator import validate

ROOT = Path(__file__).resolve().parents[2]
STUBS = ["case-system", "core-banking", "customer-kyc", "screening"]


@pytest.mark.parametrize("stub", STUBS)
def test_openapi_is_valid(stub: str) -> None:
    doc = yaml.safe_load((ROOT / "stubs" / stub / "openapi.yaml").read_text())
    validate(doc)
    assert doc["openapi"].startswith("3.1")


@pytest.mark.parametrize("stub", STUBS)
def test_every_operation_has_an_id(stub: str) -> None:
    doc = yaml.safe_load((ROOT / "stubs" / stub / "openapi.yaml").read_text())
    for path, ops in doc["paths"].items():
        for method, op in ops.items():
            assert "operationId" in op, f"{stub} {method.upper()} {path}"


def test_stubs_are_read_only_except_the_case_system() -> None:
    for stub in ["core-banking", "customer-kyc"]:
        doc = yaml.safe_load((ROOT / "stubs" / stub / "openapi.yaml").read_text())
        methods = {m for ops in doc["paths"].values() for m in ops}
        assert methods == {"get"}, stub
