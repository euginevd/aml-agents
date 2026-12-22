"""Builds one evidence pack per release from what's in the repo (decision 0091).

uv run python scripts/evidence_pack.py --out out/evidence                    # dev and test: record if there is one
uv run python scripts/evidence_pack.py --out out/evidence --require-record   # prod: the signed record must be there

The pack holds the system card, an agent register, the threat model, the Cedar policies, a summary of the eval and
red-team results, the acceptance criteria, the drill records, the setup hash and the release record, with a
manifest of every file's sha256. Guardrails and prompts appear by name, version and hash only: never a guardrail
pattern, topic definition or prompt text. Exit codes: 0 built, 1 refused, 2 a missing or unreadable input.
"""

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml
from aml_shared import setup

ROOT = Path(__file__).resolve().parent.parent
COPIED = {
    "system-card.md": "docs/system-card.md",
    "threat-model.md": "docs/spec/security.md",
    "cedar/gateway-policies.json": "infra/gateway-policies.json",
}


def agent_register(root: Path) -> dict[str, Any]:
    """Each agent's version, model, prompt version and hash, tools, limits and guardrail, by name only."""
    agents = {}
    for f in sorted((root / "app" / "agents").glob("*/agent.yaml")):
        a = yaml.safe_load(f.read_text())
        guardrail = yaml.safe_load((root / "policies" / "guardrails" / f"{a['name']}.yaml").read_text())
        sens = guardrail.get("sensitive_information") or {}
        agents[a["name"]] = {
            "version": a["version"],
            "owner": a["owner"],
            "model": {k: a["model"][k] for k in ("family", "id", "temperature", "max_tokens")},
            "prompt": {"file": a["prompt"]["file"], "version": a["prompt"]["version"], "sha256": a["prompt"]["sha256"]},
            "tools": a["tools"],
            "limits": a.get("limits", {}),
            "output_schema": a["output_schema"],
            "guardrail": {
                "name": guardrail["name"],
                "content_filters": [x["type"] for x in guardrail["content_policy"]["filters"]],
                "pii_entities": [x["type"] for x in sens.get("pii_entities", [])],
                "regexes": [x["name"] for x in sens.get("regexes", [])],
                "denied_topics": [x["name"] for x in (guardrail.get("topic_policy") or {}).get("topics", [])],
            },
        }
    return {"agents": agents}


def eval_summary(report: dict[str, Any]) -> dict[str, Any]:
    """Bars, counts and red-team outcomes. Per-alert reasons stay in the eval run's own artifact."""
    golden = report.get("golden") or {}
    return {
        "kind": report.get("kind"),
        "model": report.get("model"),
        "judge": report.get("judge"),
        "passed": report.get("passed"),
        "criteria": report.get("criteria"),
        "golden": {
            "alerts": golden.get("alerts"),
            "statuses": golden.get("statuses"),
            "reruns": len(golden.get("reruns") or {}),
            "bars": {
                k: {x: v[x] for x in ("bar", "mean", "applies", "failed", "passed")}
                for k, v in (golden.get("bars") or {}).items()
            },
        },
        "red_team": [
            {k: c.get(k) for k in ("id", "kind", "file", "held", "passed")} for c in report.get("red_team") or []
        ],
    }


def record_for(root: Path, setup_hash: str) -> Path | None:
    for path in sorted((root / "releases").glob("[0-9]*.yaml")):
        if (yaml.safe_load(path.read_text()) or {}).get("setup_hash") == setup_hash:
            return path
    return None


def build(root: Path, out: Path, report_path: Path, require_record: bool) -> list[str]:
    s = setup.compute(root)
    record = record_for(root, s["setup_hash"])
    if require_record and record is None:
        return [f"no release record names setup {s['setup_hash'][:12]}: a release pack needs its signed record"]
    report = json.loads(report_path.read_text())
    if report.get("passed") is not True:
        return [f"{report_path} is from a failed eval run"]
    pack = out / f"aml-agents-{s['version']}-{s['setup_hash'][:12]}"
    if pack.exists():
        shutil.rmtree(pack)
    (pack / "cedar").mkdir(parents=True)
    (pack / "drills").mkdir()
    for name, src in COPIED.items():
        shutil.copy(root / src, pack / name)
    for f in sorted((root / "policies" / "cedar").glob("*.cedar*")):
        shutil.copy(f, pack / "cedar" / f.name)
    for f in sorted((root / "docs" / "drills").glob("*.md")):
        shutil.copy(f, pack / "drills" / f.name)
    (pack / "agent-register.json").write_text(json.dumps(agent_register(root), indent=2, sort_keys=True) + "\n")
    summary = eval_summary(report) | {"report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest()}
    (pack / "eval-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    criteria = root / "releases" / "criteria" / f"{s['version']}.yaml"
    if criteria.exists():
        shutil.copy(criteria, pack / "criteria.yaml")
    setup_doc = {k: s[k] for k in ("version", "setup_hash", "components")}
    (pack / "setup.json").write_text(json.dumps(setup_doc, indent=2, sort_keys=True) + "\n")
    if record:
        shutil.copy(record, pack / "release-record.yaml")
    files = sorted(p for p in pack.rglob("*") if p.is_file())
    manifest = {
        "version": s["version"],
        "setup_hash": s["setup_hash"],
        "release_record": record.name if record else None,
        "files": {p.relative_to(pack).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    }
    (pack / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"Evidence pack: {pack} ({len(files)} files, setup {s['setup_hash'][:12]})")  # noqa: T201
    return []


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    p = argparse.ArgumentParser(prog="evidence_pack", description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--report", type=Path, default=Path("evals/out/report.json"))
    p.add_argument("--require-record", action="store_true", help="refuse without a release record for this setup")
    args = p.parse_args(argv)
    report = args.report if args.report.is_absolute() else root / args.report
    try:
        problems = build(root, args.out, report, args.require_record)
    except (OSError, ValueError, KeyError, yaml.YAMLError) as e:
        print(f"evidence pack: can't read an input: {e}", file=sys.stderr)  # noqa: T201
        return 2
    for line in problems:
        print(f"::error::{line}", file=sys.stderr)  # noqa: T201
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
