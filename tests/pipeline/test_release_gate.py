"""The release gate (decision 0088), run the way the prod deploy job runs it: its step from deploy.yml, in a copy of
the repo, against signed, unsigned, no-go and expired records."""

import hashlib
import os
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest
import yaml
from aml_shared import setup

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import release_gate  # noqa: E402

TODAY = date(2027, 1, 20)


def gate_step(job: str = "deploy-prod") -> dict[str, Any]:
    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "deploy.yml").read_text())["jobs"][job]["steps"]
    return next(s for s in steps if s.get("name") == "release gate")


def bash() -> str:
    """The job runs bash. On Windows a bare `bash` is WSL's, so use the one that comes with Git."""
    if os.name != "nt":
        return shutil.which("bash") or pytest.fail("no bash on this machine")
    git = shutil.which("git")
    homes = Path(git).resolve().parents[1:3] if git else []
    found = next((h / "bin" / "bash.exe" for h in homes if (h / "bin" / "bash.exe").exists()), None)
    if found is None:
        pytest.skip("no Git Bash on this Windows machine")
    return str(found)


def run_deploy_job_gate(repo: Path) -> subprocess.CompletedProcess[str]:
    """The gate step's own command, with `uv run python` as this test's interpreter."""
    cmd = gate_step()["run"].replace("uv run python", Path(sys.executable).as_posix(), 1)
    return subprocess.run(  # noqa: S603
        [bash(), "-c", cmd], cwd=repo, capture_output=True, text=True, env=os.environ | {"PYTHONPATH": ""}
    )


def signed(repo: Path, **change: Any) -> dict[str, Any]:
    s = setup.compute(repo)
    crit = repo / "releases" / "criteria" / f"{s['version']}.yaml"
    crit.parent.mkdir(parents=True, exist_ok=True)
    doc = yaml.safe_load((ROOT / "releases" / "criteria" / f"{s['version']}.yaml").read_text())
    doc["signed"] = {
        r: {"name": f"{r} signer", "date": TODAY - timedelta(days=5)} for r in ("model_risk", "compliance")
    }
    crit.write_text(yaml.safe_dump(doc))
    record: dict[str, Any] = {
        "version": s["version"],
        "setup_hash": s["setup_hash"],
        "eval_run": {
            "url": "https://github.com/euginevd/aml-agents/actions/runs/1",
            "model": "bedrock",
            "date": TODAY - timedelta(days=3),
            "passed": True,
            "report_sha256": "a" * 64,
        },
        "criteria": {"file": str(crit.relative_to(repo)), "sha256": hashlib.sha256(crit.read_bytes()).hexdigest()},
        "decision": "go",
        "conditions": [],
        "sign_off": {
            "security": {"name": "Sam Security", "date": TODAY - timedelta(days=2)},
            "model_risk": {"name": "Mo Risk", "date": TODAY - timedelta(days=2)},
            "compliance": {"name": "Cam Compliance", "date": TODAY - timedelta(days=1)},
        },
    } | change
    (repo / "releases" / f"{s['version']}.yaml").write_text(yaml.safe_dump(record))
    return record


def test_the_gate_runs_in_prod_before_any_credentials() -> None:
    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "deploy.yml").read_text())["jobs"]["deploy-prod"]["steps"]
    names = [s.get("name") or s.get("uses", s.get("run", "")) for s in steps]
    gate = names.index("release gate")
    creds = next(i for i, n in enumerate(names) if "configure-aws-credentials" in n)
    deploy = next(i for i, s in enumerate(steps) if s.get("run", "").startswith("infra/scripts/deploy.sh"))
    assert gate < creds < deploy


def test_a_deploy_job_with_an_unsigned_setup_fails(repo: Path) -> None:
    r = run_deploy_job_gate(repo)
    assert r.returncode == 1 and "no release record names setup" in r.stderr
    record = signed(repo, sign_off={"security": {"name": "Sam Security", "date": TODAY}})
    r = run_deploy_job_gate(repo)
    assert r.returncode == 1
    assert "no sign-off from model_risk" in r.stderr and "no sign-off from compliance" in r.stderr
    assert record["setup_hash"] in (repo / "releases" / f"{record['version']}.yaml").read_text()


def test_a_signed_record_lets_the_deploy_job_through(repo: Path) -> None:
    signed(repo)
    r = run_deploy_job_gate(repo)
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"decision": "no-go"}, "is no-go"),
        ({"decision": "maybe"}, "isn't one of"),
        ({"decision": "go-with-conditions"}, "needs at least one condition"),
        ({"eval_run": {"model": "double", "passed": True}}, "must be bedrock"),
        ({"setup_hash": "b" * 64}, "no release record names setup"),
    ],
)
def test_refusals_say_why(repo: Path, change: dict[str, Any], reason: str) -> None:
    signed(repo, **change)
    assert any(reason in x for x in release_gate.gate(repo, TODAY))


def test_one_person_cant_sign_for_two_roles(repo: Path) -> None:
    rec = signed(repo)
    rec["sign_off"]["compliance"]["name"] = "Sam Security"
    signed(repo, sign_off=rec["sign_off"])
    assert any("different person" in x for x in release_gate.gate(repo, TODAY))


def test_sign_off_comes_after_the_eval_run(repo: Path) -> None:
    rec = signed(repo)
    rec["sign_off"]["security"]["date"] = TODAY - timedelta(days=10)
    signed(repo, sign_off=rec["sign_off"])
    assert any("security signed before the eval run" in x for x in release_gate.gate(repo, TODAY))


def test_criteria_changed_after_judging_is_refused(repo: Path) -> None:
    rec = signed(repo)
    (repo / rec["criteria"]["file"]).write_text("version: moved the bar\n")
    assert any("changed after the release was judged" in x for x in release_gate.gate(repo, TODAY))


def test_criteria_signed_after_the_eval_run_are_refused(repo: Path) -> None:
    rec = signed(repo)
    rec["eval_run"]["date"] = TODAY - timedelta(days=6)
    for role in rec["sign_off"].values():
        role["date"] = TODAY - timedelta(days=6)
    signed(repo, eval_run=rec["eval_run"], sign_off=rec["sign_off"])
    assert any("signed after the eval run" in x for x in release_gate.gate(repo, TODAY))


def test_unsigned_criteria_are_refused(repo: Path) -> None:
    rec = signed(repo)
    path = repo / rec["criteria"]["file"]
    doc = yaml.safe_load(path.read_text()) | {"signed": {}}
    path.write_text(yaml.safe_dump(doc))
    rec["criteria"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    (repo / "releases" / f"{rec['version']}.yaml").write_text(yaml.safe_dump(rec))
    assert any("isn't signed by model risk and compliance" in x for x in release_gate.gate(repo, TODAY))


def test_a_condition_switches_off_after_its_expiry(repo: Path) -> None:
    cond = [{"what": "Money mule alerts stay off in prod", "expires": TODAY}]
    signed(repo, decision="go-with-conditions", conditions=cond)
    assert release_gate.gate(repo, TODAY) == []
    late = release_gate.gate(repo, TODAY + timedelta(days=1))
    assert len(late) == 1 and "condition expired on 2027-01-20" in late[0]
    sys.path.insert(0, str(repo / "scripts"))
    import setup_hash

    assert setup_hash.stamp(repo)["expires"] == "2027-01-20"


def test_the_template_has_every_field_a_record_needs() -> None:
    template = yaml.safe_load((ROOT / "releases" / "template.yaml").read_text())
    problems = release_gate.shape("0.0.0", template, ROOT)
    assert all(any(w in p for w in ("sha256", "link", "criteria file", "sign-off", "different")) for p in problems)
    assert not any("decision" in p or "eval_run.model" in p for p in problems)


def test_records_in_the_repo_are_well_formed() -> None:
    assert release_gate.check_all(ROOT) == []


def test_releases_are_for_people_only() -> None:
    owners = (ROOT / ".github" / "CODEOWNERS").read_text()
    assert "\n/releases/" in owners
    deny = (ROOT / ".claude" / "settings.json").read_text()
    assert "Write(releases/[0-9]*.yaml)" in deny and "Edit(releases/[0-9]*.yaml)" in deny
