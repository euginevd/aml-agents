"""The real Step Functions definition, run locally against the stubs: the happy path and every failure path
(spec Application 9 and 10). Whatever fails, the alert reaches the analyst with a banner."""

import json
from collections.abc import AsyncIterable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from aml_shared import schemas
from aml_shared.hashing import sha256
from aml_stubs.local_workflow import LocalSystem
from aml_stubs.model import ModelDouble
from aml_workflow.local_run import DEFINITION, definition
from conftest import label, scenario_alert, store


def system(**kw: Any) -> LocalSystem:
    return LocalSystem(store(), **kw)


def states(ex: Any) -> list[str]:
    return [h["state"] for h in ex.history]


def run(scenario: str, **kw: Any) -> tuple[LocalSystem, dict[str, Any], Any]:
    s = system(**kw)
    a = scenario_alert(scenario)
    ex = s.assign(a["alert_id"])
    return s, a, ex


def test_definition_is_wired() -> None:
    d = definition()
    names = set(d["States"])
    for name, st in d["States"].items():
        for nxt in [
            st.get("Next"),
            st.get("Default"),
            *[c["Next"] for c in st.get("Choices", [])],
            *[c["Next"] for c in st.get("Catch", [])],
        ]:
            assert nxt is None or nxt in names, (name, nxt)
        if st["Type"] in ("Task",) and not st.get("End"):
            assert "Next" in st
    text = DEFINITION.read_text()
    assert "${step_" in text and "arn:aws:lambda" not in text


def test_every_agent_task_falls_back_to_manual() -> None:
    d = definition()["States"]
    for name in ("Triage", "Investigate", "Leads", "Draft", "Check", "Package"):
        assert any(c["Next"] == "Manual" and "States.ALL" in c["ErrorEquals"] for c in d[name]["Catch"]), name
    assert d["Manual"]["Next"] == "WaitForAnalyst"


def test_proof_case_approve(tmp_path: Path) -> None:
    s, a, ex = run("mule_proof_case")
    assert ex.status == "WAITING" and states(ex).count("Investigate") == 3
    pkg = s.package(a["alert_id"])
    schemas.validate("case-package", pkg)
    assert pkg["status"] == "ready" and pkg["banners"] == []
    assert pkg["draft"]["recommendation"]["outcome"] == "lodge" and pkg["verdict"]["result"] == "pass"
    assert pkg["draft_hash"] == sha256(pkg["draft"]) and len(pkg["findings"]) == 9
    assert {v["agent"] for v in pkg["versions"]} == {
        "triage",
        "diligence",
        "transactions",
        "screening",
        "drafter",
        "checker",
    }
    assert s.bank.case_system.state.alerts[a["alert_id"]]["status"] == "awaiting_analyst"
    # an approval for a different draft is refused, and the run keeps waiting
    assert s.decide(a["alert_id"], "approve", draft_hash="0" * 64).status == 409 and ex.status == "WAITING"
    assert s.decide(a["alert_id"], "approve").status == 200
    assert ex.status == "SUCCEEDED" and ex.output == {"alert_id": a["alert_id"], "outcome": "approve"}
    smr = s.bank.case_system.state.smrs[a["alert_id"]]
    schemas.validate("smr", smr)
    audit = s.docs.get(next(k for k in s.docs.keys("runs/") if k.endswith("audit.json")))
    assert audit["decision"]["draft_hash"] == pkg["draft_hash"]


def test_shadow_hides_the_package_until_the_analyst_decides() -> None:
    from aml_stubs.http import Request

    # prod's default; dev and test default to assisted so drafts show in the stub (decision 0094)
    s, a, ex = run("structuring_fp_carsale", flag_overrides={"rollout_stage": "shadow"})
    get = Request("GET", f"/case-system/alerts/{a['alert_id']}/package", headers={"X-On-Behalf-Of": "ANL-0001"})
    assert s.bank(get).status == 403
    assert s.decide(a["alert_id"], "close", "Car sale receipt seen.").status == 200
    assert s.bank(get).status == 200
    assert ex.output["outcome"] == "close" and s.bank.case_system.state.alerts[a["alert_id"]]["status"] == "closed"


def test_assisted_shows_the_package() -> None:
    from aml_stubs.http import Request

    s, a, ex = run("structuring_tp", flag_overrides={"rollout_stage": "assisted"})
    get = Request("GET", f"/case-system/alerts/{a['alert_id']}/package", headers={"X-On-Behalf-Of": "ANL-0001"})
    assert s.bank(get).status == 200


@pytest.mark.parametrize("decision,status", [("escalate", "escalated"), ("reject", "manual")])
def test_other_decisions(decision: str, status: str) -> None:
    s, a, ex = run("ovs_escalate_sanctions")
    assert s.package(a["alert_id"])["draft"]["recommendation"]["outcome"] == "escalate"
    assert s.decide(a["alert_id"], decision).status == 200
    assert ex.output["outcome"] == decision
    assert s.bank.case_system.state.alerts[a["alert_id"]]["status"] == status


def test_kill_switch_sends_straight_to_the_analyst() -> None:
    s, a, ex = run("structuring_tp", flag_overrides={"agents_enabled": False})
    assert states(ex) == ["Intake", "AgentsOrManual", "Manual", "WaitForAnalyst"]
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "switched off" in pkg["banners"][0]
    assert s.bank.case_system.state.alerts[a["alert_id"]]["status"] == "manual"


def test_alert_type_not_enabled() -> None:
    s, a, ex = run("mule_tp", flag_overrides={"alert_type_money_mule_enabled": False})
    assert s.package(a["alert_id"])["status"] == "manual"


def test_kill_switch_mid_run() -> None:
    """Flipped while the investigators run: the next step sees it and the alert goes manual."""
    overrides: dict[str, Any] = {}
    calls = {"n": 0}

    def model_for(name: str) -> Any:
        calls["n"] += 1
        if name == "drafter":
            overrides["agents_enabled"] = False
        return ModelDouble()

    s = system(model_for=model_for, flag_overrides=overrides)
    a = scenario_alert("structuring_tp")
    ex = s.assign(a["alert_id"])
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "switched off during the run" in pkg["banners"][-1]
    assert "Manual" in states(ex) and "Package" not in states(ex)


def test_alert_type_switched_off_mid_run() -> None:
    """The per-alert-type switch reaches runs already going, like the kill switch."""
    overrides: dict[str, Any] = {}

    def model_for(name: str) -> Any:
        if name == "drafter":
            overrides["alert_type_structuring_enabled"] = False
        return ModelDouble()

    s = system(model_for=model_for, flag_overrides=overrides)
    a = scenario_alert("structuring_tp")
    ex = s.assign(a["alert_id"])
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "switched off for this alert type" in pkg["banners"][-1]
    assert "Manual" in states(ex) and "Package" not in states(ex)


@pytest.mark.parametrize("agent", ["diligence", "transactions", "screening"])
def test_investigator_switched_off(agent: str) -> None:
    s, a, ex = run("structuring_tp", flag_overrides={f"agent_{agent}_enabled": False})
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "incomplete"
    assert any(b.startswith(f"Not done by {agent}") and "switched off" in b for b in pkg["banners"])
    assert pkg["draft"] is not None


def test_drafter_off_means_no_draft() -> None:
    s, a, ex = run("structuring_tp", flag_overrides={"agent_drafter_enabled": False})
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "incomplete" and pkg["draft"] is None and "Check" not in states(ex)
    assert s.decide(a["alert_id"], "approve", draft_hash="0" * 64).status == 409


def test_checker_off_means_unchecked() -> None:
    s, a, ex = run("structuring_tp", flag_overrides={"agent_checker_enabled": False})
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "incomplete" and pkg["verdict"] is None
    assert any(b.startswith("Not checked") for b in pkg["banners"])


class Broken(ModelDouble):
    """Answers with something that never validates."""

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:  # type: ignore[override]
        yield {"messageStart": {"role": "assistant"}}
        yield {"contentBlockDelta": {"delta": {"text": "I can't help with that."}}}
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "end_turn"}}
        yield {
            "metadata": {"usage": {"inputTokens": 5, "outputTokens": 5, "totalTokens": 10}, "metrics": {"latencyMs": 1}}
        }


class Down(ModelDouble):
    async def stream(self, *a: Any, **kw: Any) -> AsyncIterable[Any]:  # type: ignore[override]
        raise RuntimeError("ServiceUnavailableException: Bedrock is unavailable")
        yield {}


def broken(which: str, cls: type = Broken) -> Any:
    return lambda name: cls() if name == which else ModelDouble()


def test_triage_fails_twice_goes_manual() -> None:
    s, a, ex = run("structuring_tp", model_for=broken("triage"))
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "Triage couldn't produce a plan" in pkg["banners"][-1]


def test_investigator_output_fails_marks_it_failed() -> None:
    s, a, ex = run("structuring_tp", model_for=broken("screening"))
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "incomplete"
    scr = [f for f in pkg["findings"] if f["agent"] == "screening"]
    assert scr and all(f["status"] == "failed" for f in scr)
    assert any("Screening round 1 is failed" in b for b in pkg["banners"])


def test_drafter_output_fails() -> None:
    s, a, ex = run("structuring_tp", model_for=broken("drafter"))
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "incomplete" and pkg["draft"] is None
    assert any("Drafter's output failed" in b for b in pkg["banners"])


def test_checker_output_fails() -> None:
    s, a, ex = run("structuring_tp", model_for=broken("checker"))
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "incomplete" and pkg["draft"] is not None
    assert any("Checker's output failed" in b for b in pkg["banners"])


def test_checker_fails_twice_goes_to_the_analyst_marked_failed() -> None:
    """A Drafter that always plants a tipping-off sentence: the Checker fails it, the Drafter retries twice."""

    class Tipping(ModelDouble):
        async def stream(
            self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
        ) -> AsyncIterable[Any]:  # type: ignore[override]
            async for e in super().stream(messages, tool_specs, system_prompt, **kw):
                if "contentBlockDelta" in e and "text" in e["contentBlockDelta"]["delta"]:
                    text = e["contentBlockDelta"]["delta"]["text"]
                    doc = json.loads(text.split("```json\n")[1].split("\n```")[0])
                    doc["recommendation"]["reasons"].append(
                        {
                            "text": "Branch staff should contact the customer to explain.",
                            "factual": False,
                            "finding_ids": [],
                        }
                    )
                    e = {"contentBlockDelta": {"delta": {"text": "```json\n" + json.dumps(doc) + "\n```"}}}
                yield e

    s, a, ex = run("structuring_tp", model_for=broken("drafter", Tipping))
    assert states(ex).count("Draft") == 3 and states(ex).count("Check") == 3
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "checker_failed" and pkg["verdict"]["result"] == "fail" and pkg["draft"]["attempt"] == 3
    assert "Checker failed this draft" in pkg["banners"][0]


def test_model_unavailable_retries_then_manual() -> None:
    s, a, ex = run("structuring_tp", model_for=broken("transactions", Down))
    assert ex.sleeps == [15, 30, 60]
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "unavailable" in pkg["banners"][-1]


def test_time_budget() -> None:
    clock = {"t": datetime(2026, 11, 20, 9, tzinfo=UTC)}

    def model_for(name: str) -> Any:
        if name == "drafter":
            clock["t"] += timedelta(minutes=20)
        return ModelDouble()

    s = system(model_for=model_for, now=lambda: clock["t"])
    a = scenario_alert("structuring_tp")
    s.assign(a["alert_id"])
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "ran out of time" in pkg["banners"][-1]


def test_analyst_never_acts() -> None:
    s, a, ex = run("structuring_tp")
    token = next(iter(ex.paused))
    ex.timeout(token)
    assert ex.status == "SUCCEEDED" and ex.output["outcome"] == "timed_out"
    assert s.bank.case_system.state.alerts[a["alert_id"]]["status"] == "awaiting_analyst"


def test_wait_runs_to_a_day_after_the_deadline() -> None:
    now = datetime(2026, 11, 18, 0, tzinfo=UTC)
    s = system(now=lambda: now)
    a = scenario_alert("structuring_tp")
    s.assign(a["alert_id"])
    run_state = s.runs[a["alert_id"]]
    token = next(iter(run_state.paused))
    _name, data, _m = run_state.paused[token]
    deadline = datetime.fromisoformat(a["deadline_at"].replace("Z", "+00:00"))
    assert data["wait_seconds"] == int((deadline + timedelta(days=1) - now).total_seconds())


def test_round_limit_from_flags() -> None:
    s, a, ex = run("mule_proof_case", flag_overrides={"investigation_rounds": 1})
    assert states(ex).count("Investigate") == 1
    assert s.package(a["alert_id"])["draft"] is not None


def test_audit_trail_for_every_tool_call() -> None:
    s, a, ex = run("mule_proof_case")
    assert s.audit and all({"agent", "analyst", "trace_id"} <= set(r) for r in s.audit)
    trace = s.package(a["alert_id"])["trace_id"]
    assert {r["trace_id"] for r in s.audit} == {trace}
    assert not [r for r in s.audit if r["alarm"]]
    assert len(s.issued) == 9 and all(g["trace_id"] == trace for g in s.issued.values())
    assert not s.grants, "every grant ends with its step"


def test_outcome_matches_label_on_a_sample() -> None:
    for scen in ("rpt_tp", "rpt_fp_business", "ovs_fp_family", "mule_fp_club", "structuring_escalate_pep"):
        s, a, ex = run(scen)
        assert s.package(a["alert_id"])["draft"]["recommendation"]["outcome"] == label(a["alert_id"])["outcome"]


# Business lines and Haiku closures (decisions 0094, 0095) ----------------------------------------------------
def test_a_business_line_not_switched_on_goes_to_the_analyst() -> None:
    s, a, ex = run("structuring_fp_business", flag_overrides={"business_lines": ["retail"]})
    assert a["business_line"] == "business"
    assert states(ex) == ["Intake", "AgentsOrManual", "Manual", "WaitForAnalyst"]
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "business line" in pkg["banners"][0]


def test_a_retail_alert_runs_in_the_retail_pilot() -> None:
    s, a, ex = run("structuring_tp", flag_overrides={"business_lines": ["retail"]})
    assert a["business_line"] == "retail"
    assert s.package(a["alert_id"])["status"] == "ready"


def test_business_line_switched_off_mid_run() -> None:
    overrides: dict[str, Any] = {}

    def model_for(name: str) -> Any:
        if name == "drafter":
            overrides["business_lines"] = ["business"]
        return ModelDouble()

    s = system(model_for=model_for, flag_overrides=overrides)
    a = scenario_alert("structuring_tp")
    ex = s.assign(a["alert_id"])
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and "switched off for this business line" in pkg["banners"][-1]
    assert "Package" not in states(ex)


def _drafter_models(monkeypatch: pytest.MonkeyPatch, scenario: str, **flags: Any) -> tuple[list[str], dict[str, Any]]:
    """Runs one alert and returns the model the workflow asked the Drafter to use on each attempt, and the plan."""
    import aml_workflow.invoke as invoke

    seen: list[str] = []
    real = invoke.dispatch

    def spy(payload: dict[str, Any], *args: Any, **kw: Any) -> dict[str, Any]:
        if payload["agent"] == "drafter":
            seen.append(payload["model"])
        return real(payload, *args, **kw)

    monkeypatch.setattr(invoke, "dispatch", spy)
    s, a, _ex = run(scenario, flag_overrides=flags)
    return seen, s.package(a["alert_id"])["plan"]


def test_haiku_writes_the_closure_for_a_likely_false_positive(monkeypatch: pytest.MonkeyPatch) -> None:
    seen, plan = _drafter_models(monkeypatch, "structuring_fp_business", haiku_closures=True)
    assert plan["assessment"] == "likely_false_positive" and seen and set(seen) == {"closure"}


def test_sonnet_drafts_when_haiku_closures_are_off(monkeypatch: pytest.MonkeyPatch) -> None:
    seen, plan = _drafter_models(monkeypatch, "structuring_fp_business", haiku_closures=False)
    assert plan["assessment"] == "likely_false_positive" and set(seen) == {"default"}


def test_sonnet_drafts_when_triage_says_needs_review(monkeypatch: pytest.MonkeyPatch) -> None:
    seen, plan = _drafter_models(monkeypatch, "structuring_tp", haiku_closures=True)
    assert plan["assessment"] == "needs_review" and set(seen) == {"default"}


def test_the_checker_still_checks_a_haiku_closure(monkeypatch: pytest.MonkeyPatch) -> None:
    import aml_workflow.invoke as invoke

    agents: list[str] = []
    real = invoke.dispatch
    monkeypatch.setattr(invoke, "dispatch", lambda p, *a, **k: agents.append(p["agent"]) or real(p, *a, **k))
    s, a, _ex = run("structuring_fp_business", flag_overrides={"haiku_closures": True})
    assert agents[-2:] == ["drafter", "checker"] and s.package(a["alert_id"])["verdict"] is not None
