"""A copy of the repo's release inputs, to change without touching the checkout."""

import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ["pyproject.toml", "infra/gateway-tools.json", "infra/gateway-policies.json", "flags/definitions.yaml"]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for f in INPUTS + [
        "releases/setup-hashes.json",
        *(str(c.relative_to(ROOT)) for c in (ROOT / "releases" / "criteria").glob("*.yaml")),
    ]:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, tmp_path / f)
    shutil.copytree(ROOT / "policies", tmp_path / "policies")
    for f in (ROOT / "app" / "agents").glob("*/agent.yaml"):
        (tmp_path / f.relative_to(ROOT)).parent.mkdir(parents=True)
        shutil.copy(f, tmp_path / f.relative_to(ROOT))
    shutil.copytree(ROOT / "scripts", tmp_path / "scripts", ignore=shutil.ignore_patterns("diagrams", "__pycache__"))
    return tmp_path
