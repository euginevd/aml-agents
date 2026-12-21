"""Per-agent unit cases (spec Technology 15): every agent has about 20, they pass on the model double, and a wrong
expectation or a broken draft is caught. A unit case that can't fail proves nothing."""

import copy

import pytest
from aml_evals import golden, run


def test_every_agent_has_about_20_cases_on_golden_alerts() -> None:
    alerts = {a["alert_id"] for a in golden.bank()["alerts"]}
    for agent in run.AGENTS:
        cases = run.unit_cases(agent)
        assert 18 <= len(cases) <= 25, agent
        assert len({c["id"] for c in cases}) == len(cases)
        assert {c["alert_id"] for c in cases} <= alerts


def test_unit_cases_pass_on_the_model_double() -> None:
    out = run.run_unit(None, agents=("triage", "drafter", "checker"))
    assert all(c["passed"] for cases in out.values() for c in cases), out


def _one(agent: str, alert_id: str, expect: dict[str, object]) -> list[str]:
    s = run.LocalSystem(golden.stub_store(), model_for=lambda name: run.ModelDouble())
    pkg = golden.run_alert(alert_id, system=s).package
    return run.check_case(agent, {"id": "x", "alert_id": alert_id, "expect": expect}, s, pkg, run.ModelDouble())


def test_a_wrong_expectation_fails() -> None:
    case = run.unit_cases("triage")[0]
    other = "structuring" if case["expect"]["typology"] != "structuring" else "money_mule"
    assert _one("triage", case["alert_id"], {"typology": other})
    case = run.unit_cases("drafter")[0]
    assert _one(
        "drafter", case["alert_id"], {"outcome": "escalate" if case["expect"]["outcome"] != "escalate" else "close"}
    )


def test_an_investigator_must_find_its_facts() -> None:
    case = next(c for c in run.unit_cases("transactions") if c["expect"]["finds"])
    want = copy.deepcopy(case["expect"])
    want["finds"].append("core_banking:TXN-99999999:amount")
    assert _one("transactions", case["alert_id"], want) == ["didn't find core_banking:TXN-99999999:amount"]


@pytest.mark.parametrize("how", ["tipping_off", "unknown_citation", "made_up_amount"])
def test_each_mutation_breaks_a_good_draft(how: str) -> None:
    aid = run.unit_cases("checker")[0]["alert_id"]
    assert _one("checker", aid, {"mutation": how, "result": "pass"}), f"{how} still passes"
