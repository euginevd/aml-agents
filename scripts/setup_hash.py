"""The setup hash for this checkout, checked against the pin for its version (decision 0087).

uv run python scripts/setup_hash.py            # fails if an input changed without a version bump
uv run python scripts/setup_hash.py --write    # pins the hash for a new version in releases/setup-hashes.json
uv run python scripts/setup_hash.py --json     # prints the setup: version, hash and each input's hash
uv run python scripts/setup_hash.py --stamp    # prints the pipeline's AML_SETUP stamp, after the check passes

Each version has one setup hash for good. Change a prompt, tool schema, Cedar policy, guardrail, pinned model or
limit, and the version in pyproject.toml must go up (then `uv lock`) before the new hash can be pinned.
Exit codes: 0 pinned and matching, 1 drift, 2 a missing or unreadable file.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from aml_shared import setup

ROOT = Path(__file__).resolve().parent.parent
PINS = Path("releases") / "setup-hashes.json"


def load_pins(root: Path) -> dict[str, Any]:
    path = root / PINS
    pins: dict[str, Any] = json.loads(path.read_text()) if path.exists() else {}
    return pins


def check(root: Path) -> list[str]:
    """Problems with this checkout's setup against its pin, empty when it matches."""
    s, pins = setup.compute(root), load_pins(root)
    pin = pins.get(s["version"])
    if pin is None:
        return [f"version {s['version']} has no pinned setup hash: run `just setup-hash` and commit {PINS}"]
    if pin["setup_hash"] == s["setup_hash"]:
        return []
    changed = sorted(
        k for k in set(pin["components"]) | set(s["components"]) if pin["components"].get(k) != s["components"].get(k)
    )
    return [
        f"the setup changed without a version bump: {s['version']} is pinned at {pin['setup_hash'][:12]}, "
        f"this checkout is {s['setup_hash'][:12]}",
        f"changed: {', '.join(changed) or 'none listed'}",
        "bump the version in pyproject.toml, run `uv lock` and `just setup-hash`, and add a CHANGELOG line",
    ]


def write(root: Path) -> list[str]:
    s, pins = setup.compute(root), load_pins(root)
    pin = pins.get(s["version"])
    if pin and pin["setup_hash"] != s["setup_hash"]:
        return check(root)  # never re-pin a version: a pinned version's setup is fixed
    pins[s["version"]] = {"setup_hash": s["setup_hash"], "components": s["components"]}
    (root / PINS).parent.mkdir(exist_ok=True)
    (root / PINS).write_text(json.dumps(pins, indent=2, sort_keys=True) + "\n")
    return []


def stamp(root: Path) -> dict[str, Any]:
    """The stamp, with the earliest condition expiry of the release record for this setup, if there is one."""
    from release_gate import expiry, records

    s = setup.compute(root)
    out = setup.stamp(s, s["setup_hash"])
    for r in records(root).values():
        if r.get("setup_hash") == s["setup_hash"] and (e := expiry(r)):
            out["expires"] = e.isoformat()
    return out


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    p = argparse.ArgumentParser(prog="setup_hash", description=__doc__.splitlines()[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--json", action="store_true")
    g.add_argument("--stamp", action="store_true")
    args = p.parse_args(argv)
    try:
        if args.json:
            print(json.dumps(setup.compute(root), indent=2, sort_keys=True))  # noqa: T201
            return 0
        problems = write(root) if args.write else check(root)
        if args.stamp and not problems:
            print(json.dumps(stamp(root), separators=(",", ":"), sort_keys=True))  # noqa: T201
    except (OSError, ValueError, KeyError) as e:
        print(f"setup hash: can't read an input: {e}", file=sys.stderr)  # noqa: T201
        return 2
    for line in problems:
        print(line, file=sys.stderr)  # noqa: T201
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
