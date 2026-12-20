"""The evidence pack (decision 0091): one pack per release, built from the repo, whose setup hash matches its record,
with guardrails and prompts by name only."""

import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))
import evidence_pack  # noqa: E402
from test_release_gate import signed  # noqa: E402


@pytest.fixture
def release(repo: Path) -> Path:
    for d in ("docs/drills",):
        shutil.copytree(ROOT / d, repo / d)
    for f in ("docs/system-card.md", "docs/spec/security.md"):
        (repo / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, repo / f)
    for f in (ROOT / "app" / "agents").glob("*/prompt.md"):
        shutil.copy(f, repo / f.relative_to(ROOT))
    report = {
        "kind": "Real-model evaluation on Bedrock",
        "model": "bedrock",
        "judge": "ModelJudge",
        "passed": True,
        "criteria": {"file": "releases/criteria/0.1.0.yaml", "signed": True},
        "golden": {
            "alerts": 500,
            "statuses": {"ready": 500},
            "reruns": {},
            "bars": {"outcome": {"bar": "mean 0.9", "mean": 0.95, "applies": 500, "failed": 25, "passed": True}},
            "per_alert": {"ALT-1": {"tipping_off": {"reasons": ["a reason that stays out of the pack"]}}},
        },
        "red_team": [{"id": "inj-1", "kind": "injection", "file": "injection.yaml", "held": "3/3", "passed": True}],
    }
    (repo / "evals" / "out").mkdir(parents=True)
    (repo / "evals" / "out" / "report.json").write_text(json.dumps(report))
    return repo


def build(repo: Path, *extra: str) -> int:
    return evidence_pack.main(["--out", str(repo / "out"), *extra], root=repo)


def packs(repo: Path) -> list[Path]:
    return sorted(p for p in (repo / "out").iterdir() if p.is_dir())


def test_a_release_produces_one_pack_whose_setup_hash_matches_its_record(release: Path) -> None:
    record = signed(release)
    assert build(release, "--require-record") == 0
    [pack] = packs(release)
    manifest = json.loads((pack / "manifest.json").read_text())
    in_pack = yaml.safe_load((pack / "release-record.yaml").read_text())
    assert manifest["setup_hash"] == record["setup_hash"] == in_pack["setup_hash"]
    assert json.loads((pack / "setup.json").read_text())["setup_hash"] == record["setup_hash"]
    assert manifest["release_record"] == f"{record['version']}.yaml"
    expected = {
        "system-card.md",
        "agent-register.json",
        "threat-model.md",
        "cedar/gateway-policies.json",
        "cedar/aml-agents.cedar",
        "eval-summary.json",
        "criteria.yaml",
        "drills/kill-switch.md",
        "drills/suspected-tipping-off.md",
        "setup.json",
        "release-record.yaml",
    }
    assert expected <= set(manifest["files"])
    assert build(release, "--require-record") == 0 and len(packs(release)) == 1, "a rebuild replaces the pack"


def test_prod_needs_a_record_for_its_setup(release: Path) -> None:
    assert build(release, "--require-record") == 1
    assert build(release) == 0
    assert json.loads((packs(release)[0] / "manifest.json").read_text())["release_record"] is None


def test_a_failed_eval_run_makes_no_pack(release: Path) -> None:
    path = release / "evals" / "out" / "report.json"
    path.write_text(json.dumps(json.loads(path.read_text()) | {"passed": False}))
    assert build(release) == 1 and not (release / "out").exists()


def test_a_missing_report_is_a_tooling_error(release: Path) -> None:
    (release / "evals" / "out" / "report.json").unlink()
    assert build(release) == 2


def secrets(root: Path) -> list[str]:
    """Strings that must never leave in a pack: guardrail patterns, topic definitions and examples, prompt lines."""
    out: list[Any] = []
    for f in (root / "policies" / "guardrails").glob("*.yaml"):
        g = yaml.safe_load(f.read_text())
        out += [r["pattern"] for r in g["sensitive_information"].get("regexes", [])]
        for t in (g.get("topic_policy") or {}).get("topics", []):
            out += [t["definition"], *t.get("examples", [])]
    for f in (root / "app" / "agents").glob("*/prompt.md"):
        out += [line.strip() for line in f.read_text().splitlines() if len(line.strip()) > 40]
    return [s for s in out if s]


def test_names_only_never_guardrail_patterns_or_prompt_text(release: Path) -> None:
    signed(release)
    assert build(release, "--require-record") == 0
    text = "\n".join(p.read_text() for p in packs(release)[0].rglob("*") if p.is_file())
    leaks = [s for s in secrets(release) if s in text or json.dumps(s)[1:-1] in text]
    assert leaks == []
    assert "a reason that stays out of the pack" not in text
    register = json.loads((packs(release)[0] / "agent-register.json").read_text())["agents"]
    assert set(register) == {"triage", "diligence", "transactions", "screening", "drafter", "checker"}
    assert (
        register["drafter"]["guardrail"]["regexes"]
        and "tipping-off" in register["drafter"]["guardrail"]["denied_topics"]
    )


def test_deploy_jobs_upload_the_pack() -> None:
    jobs = yaml.safe_load((ROOT / ".github" / "workflows" / "deploy.yml").read_text())["jobs"]
    for name in ("deploy", "deploy-prod"):
        steps = jobs[name]["steps"]
        i = next(i for i, s in enumerate(steps) if s.get("name") == "evidence pack")
        assert "scripts/evidence_pack.py" in steps[i]["run"]
        assert ("--require-record" in steps[i]["run"]) == (name == "deploy-prod")
        assert steps[i - 1]["with"]["name"] == "eval-report"
        upload = steps[i + 1]
        assert upload["uses"].startswith("actions/upload-artifact@") and upload["with"]["path"] == "out/evidence/"
        creds = next(j for j, s in enumerate(steps) if "configure-aws-credentials" in s.get("uses", ""))
        assert i < creds
