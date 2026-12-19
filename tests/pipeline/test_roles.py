"""The role check passes this repo's Terraform and refuses each way round the vended boundary, for its own reason
(decision 0080)."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "infra" / "scripts" / "check_roles.py"
SPEC = importlib.util.spec_from_file_location("check_roles", SCRIPT)
assert SPEC and SPEC.loader
check_roles = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_roles)

REF = "fa91f4b2a509d80a039ea0feb16403025091a1a4"
GOOD = f"""module "role_worker" {{
  source                   = "git::https://github.com/euginevd/landing-zones.git//modules/aws/app-role?ref={REF}"
  prefix                   = local.name
  name                     = "worker"
  permissions_boundary_arn = module.vended.permissions_boundary_arn
  assume_role_policy       = data.aws_iam_policy_document.lambda_trust.json
}}
"""


def run(tmp_path: Path, tf: str) -> list[str]:
    infra = tmp_path / "infra"
    infra.mkdir()
    (infra / "main.tf").write_text(tf)
    return check_roles.check(infra)


def test_this_repo_passes() -> None:
    assert check_roles.check(ROOT / "infra") == []


def test_a_module_call_passes(tmp_path: Path) -> None:
    assert run(tmp_path, GOOD) == []


def test_a_raw_role_is_refused(tmp_path: Path) -> None:
    [p] = run(tmp_path, 'resource "aws_iam_role" "worker" {\n  name = "amla-dev-worker"\n}\n')
    assert "aws_iam_role.worker is a raw role" in p and "just new-role" in p


def test_a_stand_in_with_a_reason_is_allowed(tmp_path: Path) -> None:
    tf = 'resource "aws_iam_role" "gateway" {\n  #checkov:skip=CKV_LZ_5: sandbox stand-in\n  name = "x"\n}\n'
    assert run(tmp_path, tf) == []


def test_a_missing_boundary_is_refused(tmp_path: Path) -> None:
    [p] = run(tmp_path, GOOD.replace("  permissions_boundary_arn = module.vended.permissions_boundary_arn\n", ""))
    assert "must set permissions_boundary_arn = module.vended.permissions_boundary_arn" in p


def test_another_prefix_is_refused(tmp_path: Path) -> None:
    [p] = run(tmp_path, GOOD.replace("prefix                   = local.name", 'prefix                   = "doca-dev"'))
    assert "must set prefix = local.name" in p


@pytest.mark.parametrize(
    "arn", ["AdministratorAccess", "PowerUserAccess", "IAMFullAccess", "job-function/SystemAdministrator"]
)
def test_admin_managed_policies_are_refused(tmp_path: Path, arn: str) -> None:
    tf = f'resource "aws_iam_role_policy_attachment" "x" {{\n  policy_arn = "arn:aws:iam::aws:policy/{arn}"\n}}\n'
    [p] = run(tmp_path, tf)
    assert f"{arn} is refused for app roles" in p


@pytest.mark.parametrize("action", ['"*"', '"*:*"', '["*"]'])
def test_star_on_star_is_refused(tmp_path: Path, action: str) -> None:
    statement = f'{{ Effect = "Allow", Action = {action}, Resource = "*" }}'
    tf = f"locals {{\n  p = jsonencode({{ Statement = [{statement}] }})\n}}\n"
    [p] = run(tmp_path, tf)
    assert "allows every action on every resource" in p


def test_a_narrow_wildcard_is_fine(tmp_path: Path) -> None:
    tf = 'locals {\n  p = jsonencode({ Statement = [{ Effect = "Allow", Action = "s3:*", Resource = "*" }] })\n}\n'
    assert run(tmp_path, tf) == []


def test_two_pins_are_refused(tmp_path: Path) -> None:
    other = GOOD.replace("role_worker", "role_other").replace(REF, "0" * 40)
    [p] = run(tmp_path, GOOD + "\n" + other)
    assert "pinned at more than one landing-zones commit" in p


def test_exit_codes(tmp_path: Path) -> None:
    (tmp_path / "infra").mkdir()
    empty = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "infra")], capture_output=True, text=True)
    assert empty.returncode == 2 and "couldn't run" in empty.stderr
    (tmp_path / "infra" / "main.tf").write_text('resource "aws_iam_role" "x" {\n}\n')
    bad = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "infra")], capture_output=True, text=True)
    assert bad.returncode == 1 and "raw role" in bad.stderr
