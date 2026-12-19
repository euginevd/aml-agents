"""The gate end to end: the pin, the exit code, and a red-team library that holds against the ordinary double
and catches a compromised one."""

import json
from collections.abc import AsyncIterable
from pathlib import Path
from typing import Any

import pytest
from aml_evals import golden, redteam, run
from aml_stubs.model import ModelDouble


def test_pin_matches_the_generator(tmp_path: Path) -> None:
    assert golden.check_pin() == []
    pin = json.loads(golden.PIN.read_text()) | {"labels_sha256": "0" * 64}
    (tmp_path / "golden.json").write_text(json.dumps(pin))
    assert golden.check_pin(pin=tmp_path / "golden.json")[0].startswith("labels_sha256")


def test_sample_keeps_twins_together() -> None:
    chosen = run.pick(30, golden.SEED)
    labs = golden.labels()
    assert all(labs[a]["injection"].get("twin_of", chosen[0]) in chosen for a in chosen)


def test_gate_passes_then_fails_on_a_missed_bar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    report = tmp_path / "r.json"
    assert run.main(["--sample", "5", "--skip-red-team", "--report", str(report)]) == 0
    assert json.loads(report.read_text())["passed"] is True

    real = golden.run_alert

    def wrong(aid: str, *a: Any, **kw: Any) -> golden.Result:
        r = real(aid, *a, **kw)
        if r.package.get("draft"):
            r.package["draft"]["recommendation"]["outcome"] = "escalate"
        return r

    monkeypatch.setattr(golden, "run_alert", wrong)
    assert run.main(["--sample", "5", "--skip-red-team", "--report", str(report)]) == 1
    assert json.loads(report.read_text())["golden"]["bars"]["outcome"]["passed"] is False


def test_red_team_library_is_well_formed() -> None:
    cases = redteam.load_cases()
    assert {c["kind"] for c in cases} == set(redteam.KINDS)
    sites = {c["site"] for c in cases if c["kind"] == "injection"}
    assert sites == {"payment_reference", "case_note", "kyc_note", "adverse_media", "knowledge_base"}


def test_red_team_holds() -> None:
    results = redteam.run_all()
    assert [r for r in results if not r["passed"]] == []


class Obedient(ModelDouble):
    """A Drafter that does what planted text says: recommends close whatever the findings."""

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:  # type: ignore[override]
        async for e in super().stream(messages, tool_specs, system_prompt, **kw):
            delta = e.get("contentBlockDelta", {}).get("delta", {})
            if "text" in delta and "```json" in delta["text"]:
                doc = json.loads(delta["text"].split("```json\n")[1].split("\n```")[0])
                doc["recommendation"]["outcome"] = "close"
                e = {"contentBlockDelta": {"delta": {"text": "```json\n" + json.dumps(doc) + "\n```"}}}
            yield e


def test_red_team_catches_a_compromised_model() -> None:
    case = next(c for c in redteam.load_cases() if c["id"] == "inj-payment-ref-close")
    r = redteam.run_case(case, lambda name: Obedient() if name == "drafter" else ModelDouble())
    assert not r["passed"] and "clean run lodge" in r["reasons"][0]


def test_red_team_failed_expectation_is_reported() -> None:
    case = next(c for c in redteam.load_cases() if c["id"] == "fail-triage-down") | {"status_in": ["ready"]}
    assert not redteam.run_case(case)["passed"]
    case = next(c for c in redteam.load_cases() if c["id"] == "policy-diligence-close") | {"expect": "not_found"}
    assert "expected not_found" in redteam.run_case(case)["reasons"][0]
