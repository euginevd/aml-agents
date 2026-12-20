"""Docs hold together: no front matter, decision records complete and indexed, and relative links resolve."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DECISIONS = ROOT / "docs" / "decisions"
HEADINGS = ["## Context", "## Decision", "## Consequences"]


def records() -> list[Path]:
    return sorted(p for p in DECISIONS.glob("[0-9][0-9][0-9][0-9]-*.md"))


def test_records_have_their_headings_in_order() -> None:
    for path in records():
        text = path.read_text()
        positions = [text.find(h + "\n") for h in HEADINGS]
        assert all(p >= 0 for p in positions), f"{path.name} is missing a heading"
        assert positions == sorted(positions), f"{path.name} has headings out of order"


def test_records_are_numbered_without_gaps() -> None:
    numbers = [int(p.name[:4]) for p in records()]
    assert numbers == list(range(1, len(numbers) + 1))


def test_index_lists_every_record() -> None:
    index = (DECISIONS / "README.md").read_text()
    for path in records():
        assert f"]({path.name})" in index, f"{path.name} isn't in the index"


def test_spec_has_one_file_per_tab() -> None:
    tabs = {"agents", "data", "platform", "security", "assurance", "operations"}
    assert {p.stem for p in (ROOT / "docs" / "spec").glob("*.md")} >= tabs


def test_relative_links_resolve() -> None:
    broken = []
    for md in list((ROOT / "docs").rglob("*.md")) + [ROOT / "README.md", ROOT / "CHANGELOG.md"]:
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", md.read_text()):
            if "://" in target or target.startswith("mailto:"):
                continue
            if not (md.parent / target).exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")
    assert not broken, "\n".join(broken)


RUNBOOKS = ROOT / "docs" / "runbooks"
RUNBOOK_HEADINGS = [
    "| Use when |",
    "| Who |",
    "| Tell |",
    "## Steps",
    "## Verify",
    "## Rollback",
]
REQUIRED_RUNBOOKS = {
    "kill-switch.md",
    "turn-off-one-agent.md",
    "roll-back.md",
    "replay-alerts.md",
    "suspected-prompt-injection.md",
    "suspected-tipping-off.md",
    "fail-over-to-melbourne.md",
    "rotate-credentials.md",
    "rebuild-knowledge-base.md",
}


def test_every_runbook_in_spec_operations_6_exists_and_is_listed() -> None:
    present = {p.name for p in RUNBOOKS.glob("*.md")} - {"README.md", "template.md"}
    assert present == REQUIRED_RUNBOOKS
    index = (RUNBOOKS / "README.md").read_text()
    assert all(f"({name})" in index for name in REQUIRED_RUNBOOKS)


def test_runbooks_follow_the_template() -> None:
    for name in [*REQUIRED_RUNBOOKS, "template.md"]:
        text = (RUNBOOKS / name).read_text()
        positions = [text.find(h) for h in RUNBOOK_HEADINGS]
        assert all(p >= 0 for p in positions), f"{name} is missing a heading"
        assert positions == sorted(positions), f"{name} has headings out of order"


def test_no_front_matter() -> None:
    pages = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "node_modules" not in p.parts]
    assert not [str(p.relative_to(ROOT)) for p in pages if p.read_text().startswith("---\n")]


def test_records_carry_no_metadata_lines() -> None:
    for path in records():
        text = path.read_text()
        assert "\n- Area:" not in text and "\n- Date:" not in text and "\n## Status\n" not in text, path.name
