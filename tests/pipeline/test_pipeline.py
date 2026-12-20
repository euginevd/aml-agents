"""The pipeline holds together without running it: actions pinned to the landing zone's SHAs, prod off, every image
repository built, and the landing zone's policy checks shipped switched off (decision 0067, 0069)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
AGENTS = ["triage", "diligence", "transactions", "screening", "drafter", "checker"]

# The pins the landing zone uses (its .github/workflows). Add one here only after it's pinned there.
PINNED = {
    "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
    "actions/setup-python": "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
    "aws-actions/configure-aws-credentials": "789683517d297d8e6dae7a179e3ab5483a61a739",
    "hashicorp/setup-terraform": "dfe3c3f87815947d99a8997f908cb6525fc44e9e",
    "open-policy-agent/setup-opa": "b2b258e089860efaadaaf71bf6e3aecb4a3eeff1",
    "aquasecurity/trivy-action": "ed142fd0673e97e23eac54620cfb913e5ce36c25",
    "gitleaks/gitleaks-action": "e0c47f4f8be36e29cdc102c57e68cb5cbf0e8d1e",
    "github/codeql-action/upload-sarif": "536ab0cf61cdc964bbc218ac93b5274e7c297b2c",
    "zizmorcore/zizmor-action": "1b4550e929643b8b26a62303c6bd64814271a4f1",
    "actions/upload-artifact": "cf430e030ddbb5b0abf93d22962f4752f3646cd9",
    "actions/download-artifact": "9000827ccba6bdab643e8b6fd33ac0654aef8333",
}


def workflow(name: str) -> dict:  # type: ignore[type-arg]
    return yaml.safe_load((WORKFLOWS / name).read_text())


def test_every_action_is_pinned_to_the_landing_zones_sha() -> None:
    for path in sorted(WORKFLOWS.iterdir()):
        for action, ref in re.findall(r"uses:\s*([\w./-]+)@(\S+)", path.read_text()):
            assert PINNED.get(action) == ref, f"{path.name}: {action}@{ref} isn't a landing zone pin"


def test_workflows_grant_nothing_by_default() -> None:
    for path in sorted(WORKFLOWS.iterdir()):
        assert yaml.safe_load(path.read_text())["permissions"] == {}, path.name


def test_prod_deploy_is_wired_but_off() -> None:
    jobs = workflow("deploy.yml")["jobs"]
    assert jobs["deploy-prod"]["if"].startswith("false &&")
    assert jobs["deploy-prod"]["environment"] == "prod"
    assert {"environment": "prod"} in jobs["deploy"]["strategy"]["matrix"]["exclude"]
    assert jobs["deploy"]["strategy"]["max-parallel"] == 1
    assert set(jobs["deploy"]["needs"]) == {"checks", "evals"}


def test_cloud_jobs_wait_for_the_landing_zone() -> None:
    jobs = workflow("deploy.yml")["jobs"]
    assert "vars.FIRST_ENVIRONMENT != ''" in jobs["plan"]["if"]
    assert "vars.ENVIRONMENTS_JSON != ''" in jobs["deploy"]["if"]
    for name, job in jobs.items():
        cloud = "id-token" in job["permissions"]
        assert cloud == (name in {"plan", "deploy", "deploy-prod"}), name


def test_policy_checks_ship_switched_off() -> None:
    for name in ["policy", "security", "workflows"]:
        assert (WORKFLOWS / f"{name}.yml.disabled").exists()
        assert not (WORKFLOWS / f"{name}.yml").exists()


def test_deploy_builds_every_repository() -> None:
    script = (ROOT / "infra" / "scripts" / "deploy.sh").read_text()
    assert 'build "agent-$agent" app/agents/Dockerfile' in script
    assert re.search(r"for agent in " + " ".join(AGENTS) + r"; do", script)
    for key, file in [
        ("workflow", "app/Dockerfile.lambda"),
        ("tools", "app/Dockerfile.lambda"),
        ("stubs", "stubs/Dockerfile"),
    ]:
        assert f"build {key} {file}" in script
        assert (ROOT / file).exists()
    registry = (ROOT / "infra" / "registry.tf").read_text()
    assert '["workflow", "tools"]' in registry and '["stubs"]' in registry and '"agent-${a}"' in registry
    assert (ROOT / "app" / "agents" / "Dockerfile").exists()


def test_images_hold_no_labels_or_local_state() -> None:
    ignore = (ROOT / ".dockerignore").read_text().split()
    for path in ["data/out", "evals/out", ".venv", "**/*.tfstate*"]:
        assert path in ignore
    stubs = (ROOT / "stubs" / "Dockerfile").read_text()
    assert "labels.jsonl" not in stubs and "cp /tmp/bank/bank.json" in stubs


def test_images_are_reproducible() -> None:
    """Every image starts from a base pinned by digest and installs third-party packages only when their hashes match
    uv.lock (decision 0081)."""
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    for path in ("app/agents/Dockerfile", "app/Dockerfile.lambda", "stubs/Dockerfile"):
        text = (root / path).read_text()
        assert re.search(r"^ARG PYTHON_IMAGE=\S+@sha256:[0-9a-f]{64}$", text, re.MULTILINE), path
        assert "--require-hashes" in text and "--no-emit-workspace" in text, path
        hashless = [line for line in text.splitlines() if "--no-hashes" in line]
        assert all("--only-emit-workspace" in line for line in hashless), path


def test_plan_and_deploy_stamp_the_setup_hash() -> None:
    """env.sh refuses a setup that changed without a version bump and stamps the release on the workflow
    (decision 0087), so every cloud job needs the Python environment first."""
    env = (ROOT / "infra" / "scripts" / "env.sh").read_text()
    assert "scripts/setup_hash.py --stamp" in env and "export TF_VAR_setup" in env
    for name, job in workflow("deploy.yml")["jobs"].items():
        if name not in {"plan", "deploy", "deploy-prod"}:
            continue
        runs = [s.get("run", "") for s in job["steps"]]
        sync = next(i for i, r in enumerate(runs) if "uv sync --frozen" in r)
        script = next(i for i, r in enumerate(runs) if r.startswith("infra/scripts/"))
        assert sync < script, name
