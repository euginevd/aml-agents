"""The release gate (decision 0088): a production deploy needs a signed release record for this checkout's setup hash.

uv run python scripts/release_gate.py              # exit 0 if a signed record covers this setup, else 1
uv run python scripts/release_gate.py --check      # every record in releases/ is well formed (for `just check`)

A record is releases/<version>.yaml. It's signed when it names this setup hash, a passing real-model eval run, the
criteria file it was judged against (unchanged since), a go or go-with-conditions decision, and a sign-off by
three different people for security, model risk and compliance. A condition is an exception with an expiry date:
once it passes, the record stops counting and the deployed workflow reports drift. People write and sign records;
agents never do (AGENTS.md rule 9). Exit codes: 0 pass, 1 refused, 2 a missing or unreadable file.
"""

import argparse
import hashlib
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from aml_evals import criteria as acceptance
from aml_shared import setup

ROOT = Path(__file__).resolve().parent.parent
RELEASES = Path("releases")
ROLES = ("security", "model_risk", "compliance")
DECISIONS = ("go", "go-with-conditions", "no-go")
HEX = re.compile(r"^[0-9a-f]{64}$")


def records(root: Path) -> dict[str, dict[str, Any]]:
    out = {}
    for path in sorted((root / RELEASES).glob("[0-9]*.yaml")):
        out[path.stem] = yaml.safe_load(path.read_text()) or {}
    return out


def _date(v: Any) -> Any:
    return v if hasattr(v, "isoformat") and not isinstance(v, datetime) else None


def shape(version: str, r: dict[str, Any], root: Path) -> list[str]:
    """What's wrong with a record whatever the date: missing fields, a bad decision, an unsigned role."""
    p = []
    if r.get("version") != version:
        p.append(f"version {r.get('version')!r} doesn't match the file name {version}")
    if not HEX.match(str(r.get("setup_hash", ""))):
        p.append("setup_hash isn't a sha256")
    run = r.get("eval_run") or {}
    if run.get("model") != "bedrock":
        p.append("eval_run.model must be bedrock: a model double run proves plumbing, not the model")
    if run.get("passed") is not True:
        p.append("eval_run.passed isn't true")
    if not str(run.get("url", "")).startswith("https://"):
        p.append("eval_run.url isn't a link to the run")
    if not HEX.match(str(run.get("report_sha256", ""))):
        p.append("eval_run.report_sha256 isn't a sha256")
    if not _date(run.get("date")):
        p.append("eval_run.date isn't a date")
    crit = r.get("criteria") or {}
    cpath = root / str(crit.get("file", ""))
    if not crit.get("file") or not cpath.is_file():
        p.append(f"criteria file {crit.get('file')!r} isn't in the repo")
    elif hashlib.sha256(cpath.read_bytes()).hexdigest() != crit.get("sha256"):
        p.append(f"{crit['file']} changed after the release was judged against it")
    else:
        try:
            c = acceptance.load(cpath)
            if not c.signed:
                p.append(f"{crit['file']} isn't signed by model risk and compliance")
            elif _date(run.get("date")) and c.signed_on and c.signed_on > run["date"]:
                p.append(f"{crit['file']} was signed after the eval run: criteria come first (decision 0089)")
        except ValueError as e:
            p.append(str(e))
    decision = r.get("decision")
    conditions = r.get("conditions") or []
    if decision not in DECISIONS:
        p.append(f"decision {decision!r} isn't one of {', '.join(DECISIONS)}")
    if decision == "go-with-conditions" and not conditions:
        p.append("go-with-conditions needs at least one condition")
    if decision == "go" and conditions:
        p.append("a go decision has no conditions; use go-with-conditions")
    for i, c in enumerate(conditions):
        if not c.get("what") or not _date(c.get("expires")):
            p.append(f"condition {i + 1} needs what and an expires date")
    signed = r.get("sign_off") or {}
    names = []
    for role in ROLES:
        s = signed.get(role) or {}
        if not s.get("name") or not _date(s.get("date")):
            p.append(f"no sign-off from {role}")
            continue
        names.append(s["name"])
        if _date(run.get("date")) and s["date"] < run["date"]:
            p.append(f"{role} signed before the eval run")
    if len(names) != len(set(names)):
        p.append("each role signs as a different person")
    return p


def expiry(r: dict[str, Any]) -> Any:
    """The earliest condition expiry, after which the record no longer counts."""
    dates = [c["expires"] for c in r.get("conditions") or [] if _date(c.get("expires"))]
    return min(dates) if dates else None


def gate(root: Path, today: Any) -> list[str]:
    s = setup.compute(root)
    found = {v: r for v, r in records(root).items() if r.get("setup_hash") == s["setup_hash"]}
    if not found:
        return [
            f"no release record names setup {s['setup_hash'][:12]} (version {s['version']}): "
            f"add releases/{s['version']}.yaml"
        ]
    version, r = next(iter(found.items()))
    problems = shape(version, r, root)
    if r.get("decision") == "no-go":
        problems.append(f"release {version} is no-go")
    if (e := expiry(r)) and today > e:
        problems.append(f"release {version}'s condition expired on {e.isoformat()}: re-sign before deploying")
    return [f"releases/{version}.yaml: {x}" for x in problems]


def check_all(root: Path) -> list[str]:
    out = [f"releases/{v}.yaml: {x}" for v, r in records(root).items() for x in shape(v, r, root)]
    for path in sorted((root / RELEASES / "criteria").glob("*.yaml")):
        try:
            acceptance.load(path)
        except ValueError as e:
            out.append(f"releases/criteria/{e}")
    return out


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    p = argparse.ArgumentParser(prog="release_gate", description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true", help="check every record's shape, not this setup's")
    args = p.parse_args(argv)
    try:
        problems = check_all(root) if args.check else gate(root, datetime.now(UTC).date())
    except (OSError, ValueError, KeyError, yaml.YAMLError) as e:
        print(f"release gate: can't read an input: {e}", file=sys.stderr)  # noqa: T201
        return 2
    for line in problems:
        print(f"::error::{line}" if not args.check else line, file=sys.stderr)  # noqa: T201
    if not problems and not args.check:
        print("A signed release record covers this setup.")  # noqa: T201
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
