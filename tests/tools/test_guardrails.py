"""Guardrails profiles match spec Data 6 and Security 4: prompt attack on, identity numbers never, dates of birth
only for Screening, tipping-off phrases blocked on output, grounding on the Drafter."""

import re
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
AGENTS = ["triage", "diligence", "transactions", "screening", "drafter", "checker"]


def profile(agent: str) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load((ROOT / "policies" / "guardrails" / f"{agent}.yaml").read_text())
    return doc


def tipping_phrases() -> list[str]:
    text = (ROOT / "knowledge" / "tipping-off.md").read_text()
    line = next(x for x in text.splitlines() if x.startswith("- Phrases to never use"))
    return re.findall(r'"([^"]+)"', line)


def test_one_profile_per_agent() -> None:
    assert sorted(p.stem for p in (ROOT / "policies" / "guardrails").glob("*.yaml")) == sorted(AGENTS)


@pytest.mark.parametrize("agent", AGENTS)
def test_profile(agent: str) -> None:
    p = profile(agent)
    assert p["name"] == f"aml-agents-{agent}" and p["agent"] == agent
    attack = next(f for f in p["content_policy"]["filters"] if f["type"] == "PROMPT_ATTACK")
    assert attack["input_strength"] == "HIGH"
    names = {e["type"] for e in p["sensitive_information"]["pii_entities"]}
    assert {"DRIVER_ID", "US_PASSPORT_NUMBER", "CREDIT_DEBIT_CARD_NUMBER"} <= names
    regexes = {r["name"]: r for r in p["sensitive_information"]["regexes"]}
    assert {"au-tax-file-number", "au-passport-number", "full-account-number"} <= set(regexes)
    assert ("date-of-birth" in regexes) is (agent != "screening")
    assert p["sensitive_information"]["dates_of_birth_allowed"] is (agent == "screening")
    assert set(p["word_policy"]["words"]) == set(tipping_phrases())
    assert p["word_policy"]["output_enabled"] and not p["word_policy"]["input_enabled"]
    assert any(t["name"] == "tipping-off" and t["type"] == "DENY" for t in p["topic_policy"]["topics"])
    assert ("contextual_grounding" in p) is (agent == "drafter")


def test_regexes_catch_what_they_should() -> None:
    rx = {r["name"]: re.compile(r["pattern"]) for r in profile("drafter")["sensitive_information"]["regexes"]}
    assert rx["au-tax-file-number"].search("TFN 495 720 616")
    assert rx["au-passport-number"].search("passport X1388575")
    assert rx["full-account-number"].search("BSB 000-662 551964574")
    assert rx["date-of-birth"].search("date of birth 1975-06-26")
    assert not rx["full-account-number"].search("account ****4574")
    assert not rx["au-tax-file-number"].search("$9,850.00 on 2026-11-03")
