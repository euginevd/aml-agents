"""Docs hold together: no front matter, decision records complete and indexed, and relative links resolve."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DECISIONS = ROOT / "docs" / "decisions"
HEADINGS = ["## Context", "## Risks", "## Decision", "## Rationale", "## Alternatives", "## Implications", "## Review"]
LAST_OLD = 104  # these leave out a heading they never had an answer for


def records() -> list[Path]:
    return sorted(DECISIONS.rglob("[0-9][0-9][0-9][0-9]-*.md"), key=lambda p: p.name)


def test_records_have_their_headings_in_order() -> None:
    for path in records():
        text = path.read_text(encoding="utf-8")
        found = [line for line in text.splitlines() if line.startswith("## ")]
        assert found == [h for h in HEADINGS if h in found], f"{path.name} has headings out of order"
        must = ["## Decision"] if int(path.name[:4]) <= LAST_OLD else HEADINGS
        assert all(h in found for h in must if h != "## Alternatives"), f"{path.name} is missing a heading"


def test_records_are_numbered_without_gaps() -> None:
    numbers = [int(p.name[:4]) for p in records()]
    assert numbers == list(range(1, len(numbers) + 1))


def test_index_lists_every_record() -> None:
    index = (DECISIONS / "README.md").read_text(encoding="utf-8")
    for path in records():
        assert f"]({path.relative_to(DECISIONS).as_posix()})" in index, f"{path.name} isn't in the index"


# The design doc's repo map (docs/context.md): where each tab lands.
TABS = {
    "Context": "context.md",
    "Vision": "intent.md",
    "Business": "spec/business.md",
    "Data": "spec/data.md",
    "Application": "spec/application.md",
    "Technology": "spec/technology.md",
    "Security": "spec/security.md",
    "Assurance": "spec/assurance.md",
    "Delivery": "delivery.md",
    "Operations": "spec/operations.md",
    "Glossary": "glossary.md",
}


def test_every_tab_has_its_file_and_is_in_the_docs_index() -> None:
    index = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    for tab, path in TABS.items():
        assert (ROOT / "docs" / path).exists(), f"{tab} tab has no docs/{path}"
        assert f"| {tab} | [{path}]({path}) |" in index, f"docs/README.md doesn't map {tab} to {path}"


def test_repo_map_in_context_matches_the_files() -> None:
    context = (ROOT / "docs" / "context.md").read_text(encoding="utf-8")
    for tab, path in TABS.items():
        assert f"| {tab} | docs/{path} |" in context, f"context.md's repo map doesn't put {tab} at docs/{path}"


def test_spec_holds_only_mapped_tabs() -> None:
    spec = {p.name for p in (ROOT / "docs" / "spec").glob("*.md")}
    mapped = {p.removeprefix("spec/") for p in TABS.values() if p.startswith("spec/")}
    assert spec - mapped == {"dependencies.md"}, "a spec file isn't in the repo map"


def test_relative_links_resolve() -> None:
    broken = []
    for md in list((ROOT / "docs").rglob("*.md")) + [ROOT / "README.md", ROOT / "CHANGELOG.md"]:
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", md.read_text(encoding="utf-8")):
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
    present = {p.name for p in RUNBOOKS.glob("*.md") if not p.name.startswith("tabletop-")} - {
        "README.md",
        "template.md",
        "aws-exit.md",
    }
    assert present == REQUIRED_RUNBOOKS
    index = (RUNBOOKS / "README.md").read_text(encoding="utf-8")
    assert all(f"({name})" in index for name in REQUIRED_RUNBOOKS)


def test_runbooks_follow_the_template() -> None:
    for name in [*REQUIRED_RUNBOOKS, "template.md"]:
        text = (RUNBOOKS / name).read_text(encoding="utf-8")
        positions = [text.find(h) for h in RUNBOOK_HEADINGS]
        assert all(p >= 0 for p in positions), f"{name} is missing a heading"
        assert positions == sorted(positions), f"{name} has headings out of order"


def test_no_front_matter() -> None:
    pages = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "node_modules" not in p.parts]
    assert not [str(p.relative_to(ROOT)) for p in pages if p.read_text(encoding="utf-8").startswith("---\n")]


def test_records_carry_no_metadata_lines() -> None:
    for path in records():
        text = path.read_text(encoding="utf-8")
        assert "\n- Area:" not in text and "\n- Date:" not in text and "\n## Status\n" not in text, path.name


DRILLS = ROOT / "docs" / "drills"
DRILLED = {"kill-switch.md": "kill-switch.md", "suspected-tipping-off.md": "suspected-tipping-off.md"}
DRILL_FIELDS = ["| Date |", "| Environment |", "| What was tested |", "| Who |", "| Time to stop |", "| Result |"]
DRILL_SECTIONS = ["### What happened", "### Findings", "### Follow-ups"]


def test_drilled_runbooks_link_to_their_drill_records_and_back() -> None:
    index = (DRILLS / "README.md").read_text(encoding="utf-8")
    for runbook, record in DRILLED.items():
        assert f"(../drills/{record})" in (RUNBOOKS / runbook).read_text(encoding="utf-8"), (
            f"{runbook} doesn't link its drill record"
        )
        assert f"(../runbooks/{runbook})" in (DRILLS / record).read_text(encoding="utf-8"), (
            f"{record} doesn't link its runbook"
        )
        assert f"({record})" in index, f"{record} isn't in the drills index"


def test_drill_entries_follow_the_record_format() -> None:
    records = sorted(p for p in DRILLS.glob("*.md") if p.name != "README.md")
    assert {p.name for p in records} == set(DRILLED.values())
    for path in records:
        entries = re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)[1:]
        assert entries, f"{path.name} has no entry"
        for entry in entries:
            head = entry.splitlines()[0]
            assert re.match(
                r"^(YYYY-MM-DD|\d{4}-\d{2}-\d{2}): (live drill in (dev|test|prod)|tabletop|walk-through)$", head
            ), head
            positions = [entry.find(h) for h in DRILL_FIELDS + DRILL_SECTIONS]
            assert all(p >= 0 for p in positions), f"{path.name} {head} is missing a field"
            assert positions == sorted(positions), f"{path.name} {head} has fields out of order"


def test_tabletop_scenario_is_listed_and_records_its_result() -> None:
    text = (RUNBOOKS / "tabletop-tipping-off.md").read_text(encoding="utf-8")
    heads = ["## Scenario", "## Injects", "## Questions to close on", "## Expected", "## Record"]
    positions = [text.find(h + "\n") for h in heads]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    assert "(../drills/suspected-tipping-off.md)" in text
    assert "(tabletop-tipping-off.md)" in (RUNBOOKS / "README.md").read_text(encoding="utf-8")
    assert "(../drills/README.md)" in (RUNBOOKS / "README.md").read_text(encoding="utf-8")


def test_aws_exit_plan_exists_on_the_template_and_is_listed() -> None:
    page = (RUNBOOKS / "aws-exit.md").read_text(encoding="utf-8")
    assert all(h in page for h in RUNBOOK_HEADINGS)
    assert "(aws-exit.md)" in (RUNBOOKS / "README.md").read_text(encoding="utf-8")
