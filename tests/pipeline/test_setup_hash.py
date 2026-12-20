"""The setup hash (decision 0087): one fingerprint per version over every input that shapes behaviour, and a check
that fails when one changes without a version bump."""

import json
import shutil
import sys
from pathlib import Path

import pytest
from aml_shared import setup

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import setup_hash  # noqa: E402

INPUTS = ["pyproject.toml", "infra/gateway-tools.json", "infra/gateway-policies.json", "flags/definitions.yaml"]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for f in INPUTS + [str(setup_hash.PINS)]:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, tmp_path / f)
    shutil.copytree(ROOT / "policies", tmp_path / "policies")
    for f in (ROOT / "app" / "agents").glob("*/agent.yaml"):
        (tmp_path / f.relative_to(ROOT)).parent.mkdir(parents=True)
        shutil.copy(f, tmp_path / f.relative_to(ROOT))
    return tmp_path


def bump(root: Path, to: str) -> None:
    p = root / "pyproject.toml"
    p.write_text(p.read_text().replace(f'version = "{setup.version(ROOT)}"', f'version = "{to}"', 1))


def test_this_checkout_matches_its_pin() -> None:
    assert setup_hash.check(ROOT) == []


def test_every_input_is_covered() -> None:
    names = set(setup.compute(ROOT)["components"])
    agents = {p.name for p in (ROOT / "app" / "agents").iterdir() if (p / "agent.yaml").exists()}
    assert names == {f"agent:{a}" for a in agents} | {f"guardrail:{a}" for a in agents} | {
        "tools",
        "gateway-policies",
        "cedar",
        "limits",
    }


def test_a_cedar_policy_edit_without_a_version_bump_fails(repo: Path) -> None:
    path = repo / "infra" / "gateway-policies.json"
    policies = json.loads(path.read_text())
    policies[0]["statement"] = policies[0]["statement"].replace('context.input has "_run"', "true")
    path.write_text(json.dumps(policies))
    problems = setup_hash.check(repo)
    assert "without a version bump" in problems[0] and problems[1] == "changed: gateway-policies"
    assert setup_hash.main([], root=repo) == 1


@pytest.mark.parametrize(
    ("file", "old", "new", "component"),
    [
        (
            "app/agents/drafter/agent.yaml",
            "au.anthropic.claude-sonnet-5-5",
            "au.anthropic.claude-haiku-5-5",
            "agent:drafter",
        ),
        ("app/agents/checker/agent.yaml", "tokens_per_alert: 60000", "tokens_per_alert: 90000", "agent:checker"),
        ("flags/definitions.yaml", "default: 250000", "default: 300000", "limits"),
        ("policies/cedar/aml-agents.cedar", "permit", "permit ", "cedar"),
    ],
)
def test_each_kind_of_input_changes_the_hash(repo: Path, file: str, old: str, new: str, component: str) -> None:
    p = repo / file
    assert old in p.read_text()
    p.write_text(p.read_text().replace(old, new, 1))
    assert setup_hash.check(repo)[1] == f"changed: {component}"


def test_a_comment_or_key_order_isnt_a_change(repo: Path) -> None:
    p = repo / "app" / "agents" / "triage" / "agent.yaml"
    p.write_text("# reviewed\n" + p.read_text())
    assert setup_hash.check(repo) == []


def test_a_bumped_version_is_pinned_once(repo: Path) -> None:
    flags = repo / "flags" / "definitions.yaml"
    flags.write_text(flags.read_text().replace("default: 250000", "default: 300000", 1))
    bump(repo, "9.9.9")
    assert "has no pinned setup hash" in setup_hash.check(repo)[0]
    assert setup_hash.main(["--write"], root=repo) == 0
    assert setup_hash.check(repo) == []
    pins = json.loads((repo / setup_hash.PINS).read_text())
    assert pins[setup.version(ROOT)] == json.loads((ROOT / setup_hash.PINS).read_text())[setup.version(ROOT)]
    flags.write_text(flags.read_text().replace("default: 300000", "default: 350000", 1))
    assert setup_hash.main(["--write"], root=repo) == 1, "a pinned version's hash is never rewritten"


def test_a_missing_input_is_a_tooling_error(repo: Path) -> None:
    (repo / "infra" / "gateway-tools.json").unlink()
    assert setup_hash.main([], root=repo) == 2


def test_deployed_hash_matches_the_release_until_a_limit_moves() -> None:
    s = setup.compute(ROOT)
    stamp = setup.stamp(s, s["setup_hash"])
    live = dict(s["limits"]["prod"])
    assert setup.deployed_hash(stamp, "prod", live) == s["setup_hash"]
    assert setup.deployed_hash(stamp, "prod", live | {"minutes_per_alert": 30.0}) != s["setup_hash"]
    assert setup.deployed_hash(stamp, "prod", live | {"minutes_per_alert": None}) != s["setup_hash"]
