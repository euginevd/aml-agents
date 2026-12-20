"""Keeps the test and evaluation counts in README.md in step with the repository.

uv run python scripts/readme_counts.py          # fails if README.md is out of date
uv run python scripts/readme_counts.py --write  # updates README.md
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
RED_TEAM = ROOT / "evals" / "red-team"


def pytest_count() -> int:
    out = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return sum(int(n) for n in re.findall(r"^\S+\.py: (\d+)$", out, re.M))


def counts() -> dict[str, int | dict[str, int]]:
    tf = sum(
        len(re.findall(r'^run "', f.read_text(), re.M))
        for f in (ROOT / "infra").rglob("*.tftest.hcl")
        if ".terraform" not in f.parts
    )
    suites = {f.name: len(re.findall(r"^  - id:", f.read_text(), re.M)) for f in sorted(RED_TEAM.glob("*.yaml"))}
    golden = json.loads((ROOT / "evals" / "cases" / "golden.json").read_text())["alerts"]
    return {"py": pytest_count(), "tf": tf, "red": sum(suites.values()), "golden": golden, "suites": suites}


def render(text: str, c: dict) -> str:
    py, tf, red, golden = c["py"], c["tf"], c["red"], c["golden"]
    subs = [
        (r"control%20tests-\d+%20python%2C%20\d+%20terraform", f"control%20tests-{py}%20python%2C%20{tf}%20terraform"),
        (r"double-\d+%2F\d+%20held", f"double-{red}%2F{red}%20held"),
        (r"\b\d+ Python tests and \d+ Terraform tests", f"{py} Python tests and {tf} Terraform tests"),
        (r"\b\d+ golden alerts", f"{golden} golden alerts"),
        (r"\b\d+ red-team cases", f"{red} red-team cases"),
        (r"\b\d+-case red team", f"{red}-case red team"),
        (r"\bruns \d+ attack cases", f"runs {red} attack cases"),
    ]
    for name, n in c["suites"].items():
        subs.append((rf"(\]\(evals/red-team/{re.escape(name)}\) \| )\d+", rf"\g<1>{n}"))
    for pattern, repl in subs:
        text = re.sub(pattern, repl, text)
    return text


def main() -> None:
    c = counts()
    summary = f"{c['py']} pytest, {c['tf']} terraform runs, {c['red']} red-team cases, {c['golden']} golden alerts"
    old = README.read_text()
    new = render(old, c)
    if "--write" in sys.argv:
        README.write_text(new)
        print(f"README.md: {summary}")
        return
    if new != old:
        sys.exit(f"README.md counts are out of date ({summary}); run: uv run python scripts/readme_counts.py --write")
    print(f"README.md counts match ({summary})")


if __name__ == "__main__":
    main()
