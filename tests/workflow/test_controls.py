"""Regression tests for the controls the final remediation pass added or tightened (decision 0081): one run per
alert and analyst, decisions bound to the run, the switches read before the package, and the alert's token budget.
All local: the real definition and steps, the stubs and the model double."""

from typing import Any

import pytest
from aml_stubs.local_workflow import LocalSystem
from aml_stubs.model import ModelDouble
from aml_workflow.local_run import execution
from aml_workflow.steps import token_budget
from conftest import scenario_alert, store


def states(ex: Any) -> list[str]:
    return [h["state"] for h in ex.history]


def waiting(scenario: str, **kw: Any) -> tuple[LocalSystem, dict[str, Any], Any, str]:
    s = LocalSystem(store(), **kw)
    a = scenario_alert(scenario)
    ex = s.assign(a["alert_id"])
    return s, a, ex, next(iter(ex.paused))


# One run per alert and analyst -------------------------------------------------------------------------------
def test_a_repeated_assigned_event_starts_nothing() -> None:
    s, a, first, _token = waiting("structuring_tp")
    grants_before = len(s.issued)
    event = {
        "source": "bank.case-system",
        "detail-type": "alert.assigned",
        "detail": {
            "alert_id": a["alert_id"],
            "alert_type": a["alert_type"],
            "business_line": a["business_line"],
            "assigned_analyst_id": "ANL-0001",
            "raised_at": a["raised_at"],
            "deadline_at": a["deadline_at"],
        },
    }
    again = execution(s.deps()).start(event)
    assert again.status == "SUCCEEDED" and states(again) == ["Intake", "AgentsOrManual", "Duplicate"]
    assert first.status == "WAITING" and len(s.issued) == grants_before, "no second set of agents ran"
    assert any(m.get("event") == "duplicate_run" for m in s.metrics)


def test_a_retried_intake_keeps_its_own_claim() -> None:
    from aml_workflow.steps import MemoryClaims

    claims = MemoryClaims()
    assert claims.claim("run#ALT-000001#ANL-0001", "exec-1", 100, 0)
    assert claims.claim("run#ALT-000001#ANL-0001", "exec-1", 100, 1), "a Lambda retry in the same execution goes on"
    assert not claims.claim("run#ALT-000001#ANL-0001", "exec-2", 100, 2)
    assert claims.claim("run#ALT-000001#ANL-0002", "exec-3", 100, 3), "a different analyst is a different run"


# A failed intake still reaches the analyst (decision 0082) ----------------------------------------------------
def test_flags_down_at_intake_still_reaches_the_analyst() -> None:
    class FlagsDown(LocalSystem):
        def flags(self) -> Any:
            raise RuntimeError("AppConfig returned no flags")

    s = FlagsDown(store())
    a = scenario_alert("structuring_tp")
    ex = s.assign(a["alert_id"])
    assert states(ex) == ["Intake", "AgentsOrManual", "Manual", "WaitForAnalyst"]
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual"
    assert pkg["banners"] == ["The agents' switches couldn't be read: work this alert by hand."]


def test_limits_without_flags_match_the_definitions() -> None:
    from pathlib import Path

    import yaml
    from aml_workflow.steps import NO_FLAGS

    path = Path(__file__).resolve().parents[2] / "flags" / "definitions.yaml"
    defined = yaml.safe_load(path.read_text())["flags"]
    assert not NO_FLAGS.on("agents_enabled")
    for name in NO_FLAGS.values.keys() - {"agents_enabled"}:
        assert NO_FLAGS.value(name) == defined[name]["default"], name


def test_intake_retries_in_the_same_execution_and_keeps_its_claim() -> None:
    from aml_workflow.steps import MemoryClaims

    class Flaky(MemoryClaims):
        failures = 2

        def claim(self, key: str, owner: str, until: float, now: float) -> bool:
            held = super().claim(key, owner, until, now)  # the write lands, then the answer is lost
            if self.failures:
                self.failures -= 1
                raise RuntimeError("DynamoDB timed out")
            return held

    s, a, ex, _token = waiting("structuring_tp", claims=Flaky())
    assert ex.sleeps == [30, 60] and "Duplicate" not in states(ex)
    assert s.package(a["alert_id"])["draft"] is not None


# Intake edge cases (decision 0085) --------------------------------------------------------------------------
def _event(a: dict[str, Any], **detail: Any) -> dict[str, Any]:
    return {
        "source": "bank.case-system",
        "detail-type": "alert.assigned",
        "detail": {
            "alert_id": a["alert_id"],
            "alert_type": a["alert_type"],
            "business_line": a["business_line"],
            "assigned_analyst_id": "ANL-0001",
            "raised_at": a["raised_at"],
            "deadline_at": a["deadline_at"],
        }
        | detail,
    }


def test_a_retried_intake_returns_the_same_run() -> None:
    from aml_workflow.steps import MemoryClaims, trace_id

    class Flaky(MemoryClaims):
        failures = 2

        def claim(self, key: str, owner: str, until: float, now: float) -> bool:
            held = super().claim(key, owner, until, now)
            if self.failures:
                self.failures -= 1
                raise RuntimeError("DynamoDB timed out")
            return held

    s, a, ex, token = waiting("structuring_tp", claims=Flaky())
    run = ex.paused[token][1]["run"]
    assert ex.sleeps == [30, 60]
    assert run["trace_id"] == trace_id(ex.name), "the trace comes from the execution, not the attempt"
    assert run["started_at"] == ex.start_time[:19] + "Z", "the clock starts with the execution, not the attempt"
    assert trace_id(ex.name) != trace_id(ex.name + "-other")


def test_a_malformed_event_fails_the_run_at_once() -> None:
    s = LocalSystem(store())
    a = scenario_alert("structuring_tp")
    ex = execution(s.deps()).start(_event(a, alert_id="not-an-alert"))
    assert ex.status == "FAILED" and ex.output["Error"] == "SchemaError"
    assert ex.sleeps == [], "retrying can't fix the event"


def test_an_intake_that_keeps_failing_fails_the_run_for_the_alarm() -> None:
    from aml_workflow.local import StatesError
    from aml_workflow.steps import MemoryClaims

    class Down(MemoryClaims):
        def claim(self, key: str, owner: str, until: float, now: float) -> bool:
            raise StatesError("Lambda.ServiceException", "Lambda is down")

    s = LocalSystem(store(), claims=Down())
    ex = execution(s.deps()).start(_event(scenario_alert("structuring_tp")))
    # No package can be sent without a run, so the execution fails: that raises the workflow-failures alarm, and
    # the runbook redrives it under the same name. Only the first matching retrier applies, as in Step Functions.
    assert ex.status == "FAILED" and states(ex) == ["Intake"]
    assert ex.sleeps == [2, 4, 8]


def test_a_lapsed_claim_is_free_before_dynamodb_deletes_it() -> None:
    from aml_workflow.lambda_handler import claim_item
    from aml_workflow.steps import MemoryClaims

    claims = MemoryClaims()
    assert claims.claim("run#ALT-000001#ANL-0001", "exec-1", 100, 0)
    assert not claims.claim("run#ALT-000001#ANL-0001", "exec-2", 100, 99)
    assert claims.claim("run#ALT-000001#ANL-0001", "exec-2", 200, 100), "past its expiry, the claim is free"
    assert not claims.claim("run#ALT-000001#ANL-0001", "exec-1", 100, 150), "and now belongs to the new run"

    item = claim_item("run#ALT-000001#ANL-0001", "exec-2", 200.9, 150.2)
    assert item["Item"]["ttl"] == 200
    assert "#t <= :now" in item["ConditionExpression"] and item["ExpressionAttributeNames"]["#t"] == "ttl"
    assert item["ExpressionAttributeValues"][":now"] == 150


def test_an_alert_past_its_deadline_still_gets_the_agents_and_a_day() -> None:
    from datetime import datetime, timedelta

    a = scenario_alert("structuring_tp")
    deadline = datetime.fromisoformat(a["deadline_at"].replace("Z", "+00:00"))
    now = deadline + timedelta(days=3)
    s, _a, ex, token = waiting("structuring_tp", now=lambda: now)
    data = ex.paused[token][1]
    assert s.package(a["alert_id"])["draft"] is not None, "a late SMR is still owed, so the agents still draft it"
    assert data["wait_seconds"] == 86400, "the analyst gets a day, not a minute"


def test_the_time_budget_doesnt_shrink_near_the_deadline() -> None:
    from datetime import datetime, timedelta

    a = scenario_alert("structuring_tp")
    now = datetime.fromisoformat(a["deadline_at"].replace("Z", "+00:00")) - timedelta(minutes=5)
    s, _a, ex, token = waiting("structuring_tp", now=lambda: now)
    run = ex.paused[token][1]["run"]
    # The budget limits what the agents spend; the deadline watch escalates the alert. Cutting the agents off at
    # the deadline would leave the analyst without a draft just when one helps most.
    assert run["budget_until"] == (now + timedelta(minutes=run["minutes_per_alert"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    assert s.package(a["alert_id"])["draft"] is not None


def test_a_zero_token_cap_means_no_model_call() -> None:
    from aml_agent_triage import CONFIG
    from aml_runtime.models import LimitReached
    from aml_runtime.output import OutputFailed
    from aml_runtime.runner import single_call

    calls = []

    class Counting(ModelDouble):
        def stream(self, *args: Any, **kwargs: Any) -> Any:
            calls.append(1)
            return super().stream(*args, **kwargs)

    with pytest.raises((LimitReached, OutputFailed)):
        single_call(CONFIG, Counting(), "Triage this alert.", {}, lambda d: d, token_cap=0)
    assert calls == [], "zero means zero, not the agent's default cap"


# Decisions are bound to the run ------------------------------------------------------------------------------
def _record(s: LocalSystem, a: dict[str, Any], **changes: Any) -> dict[str, Any]:
    pkg = s.package(a["alert_id"])
    return {
        "alert_id": a["alert_id"],
        "decision": "approve",
        "reason": "Reviewed.",
        "analyst_id": "ANL-0001",
        "draft_hash": pkg["draft_hash"],
        "decided_at": "2026-11-20T01:00:00Z",
    } | changes


def _resume(ex: Any, token: str, record: dict[str, Any]) -> dict[str, Any]:
    ex.resume(token, record)
    return dict(ex.output)


def test_an_approval_for_another_draft_is_refused() -> None:
    s, a, ex, token = waiting("mule_proof_case")
    out = _resume(ex, token, _record(s, a, draft_hash="f" * 64))
    assert out == {"alert_id": a["alert_id"], "outcome": "refused"}
    audit = s.docs.get(next(k for k in s.docs.keys("runs/") if k.endswith("audit.json")))
    assert audit["refused"] == ["the approval doesn't name the draft this run saved"]
    assert any(m.get("event") == "decision_refused" for m in s.metrics)


def test_a_decision_by_another_analyst_is_refused() -> None:
    s, a, ex, token = waiting("mule_proof_case")
    out = _resume(ex, token, _record(s, a, analyst_id="ANL-0002"))
    assert out["outcome"] == "refused"


def test_a_decision_for_another_alert_is_refused_and_closes_nothing() -> None:
    s, a, ex, token = waiting("structuring_fp_carsale")
    out = _resume(ex, token, _record(s, a, alert_id="ALT-999999", decision="close", draft_hash=None))
    assert out["outcome"] == "refused"
    assert s.bank.case_system.state.alerts[a["alert_id"]]["status"] != "closed"
    assert not [r for r in s.audit if r["tool"] == "close_alert"]


def test_an_approval_with_no_draft_is_refused() -> None:
    s, a, ex, token = waiting("structuring_tp", flag_overrides={"agent_drafter_enabled": False})
    out = _resume(ex, token, _record(s, a, draft_hash=None))
    assert out["outcome"] == "refused"


def test_the_real_decision_still_goes_through() -> None:
    s, a, ex, _token = waiting("mule_proof_case")
    assert s.decide(a["alert_id"], "approve").status == 200
    assert ex.output == {"alert_id": a["alert_id"], "outcome": "approve"}


# The switches are read before the package --------------------------------------------------------------------
def test_kill_switch_after_the_last_agent_step_withholds_the_draft() -> None:
    overrides: dict[str, Any] = {}

    def model_for(name: str) -> Any:
        if name == "checker":
            overrides["agents_enabled"] = False  # flipped while the Checker runs, after its own switch check
        return ModelDouble()

    s = LocalSystem(store(), model_for=model_for, flag_overrides=overrides)
    a = scenario_alert("mule_proof_case")
    ex = s.assign(a["alert_id"])
    pkg = s.package(a["alert_id"])
    assert pkg["status"] == "manual" and pkg["draft"] is None
    assert states(ex)[-3:] == ["Package", "Manual", "WaitForAnalyst"]


# The alert's token budget -------------------------------------------------------------------------------------
def test_budget_is_the_smaller_of_the_agent_and_alert_caps() -> None:
    state = {
        "run": {"tokens_per_agent": 60000, "tokens_per_alert": 100000},
        "usage": {"tokens": 70000, "agent_tokens": {"drafter": 5000, "diligence": 59000}},
    }
    assert token_budget(state, "drafter") == 30000
    assert token_budget(state, "diligence") == 1000
    assert token_budget(state, "screening", share=3) == 10000
    state["usage"]["tokens"] = 100000
    assert token_budget(state, "checker") == 0


def test_every_agent_call_carries_its_budget() -> None:
    from aml_runtime import runner

    seen: list[tuple[str, int | None]] = []

    class Spy(ModelDouble):
        def __init__(self, name: str) -> None:
            super().__init__()
            self.name = name

        def stream(self, *args: Any, **kwargs: Any) -> Any:
            seen.append((self.name, runner.TOKEN_BUDGET.get()))
            return super().stream(*args, **kwargs)

    s = LocalSystem(store(), model_for=Spy)
    s.assign(scenario_alert("structuring_tp")["alert_id"])
    assert seen and all(b is not None and b > 0 for _n, b in seen)
    assert {n for n, _b in seen} == {"triage", "diligence", "transactions", "screening", "drafter", "checker"}


def test_spent_alert_budget_means_no_draft_and_a_banner() -> None:
    s, a, _ex, _t = waiting("structuring_tp", flag_overrides={"tokens_per_alert": 1})
    pkg = s.package(a["alert_id"])
    assert pkg["draft"] is None and pkg["status"] == "incomplete"
    assert any("token cap" in b for b in pkg["banners"])


@pytest.mark.parametrize("agent", ["drafter", "checker"])
def test_a_failed_answer_counts_its_tokens(agent: str) -> None:
    class Broken(ModelDouble):
        async def stream(self, *args: Any, **kwargs: Any) -> Any:  # type: ignore[override]
            yield {"messageStart": {"role": "assistant"}}
            yield {"contentBlockDelta": {"delta": {"text": "I can't help with that."}}}
            yield {"contentBlockStop": {}}
            yield {"messageStop": {"stopReason": "end_turn"}}
            usage = {"inputTokens": 500_000, "outputTokens": 0, "totalTokens": 500_000}
            yield {"metadata": {"usage": usage, "metrics": {"latencyMs": 1}}}

    s, a, _ex, _t = waiting("structuring_tp", model_for=lambda n: Broken() if n == agent else ModelDouble())
    assert s.package(a["alert_id"])["usage"]["tokens"] > 500_000


# The call to AgentCore Runtime -------------------------------------------------------------------------------
def test_the_runtime_client_waits_for_the_step_and_sends_once(monkeypatch: pytest.MonkeyPatch) -> None:
    import re
    from pathlib import Path

    from aml_workflow.invoke import RuntimeInvoker

    monkeypatch.setenv("AWS_DEFAULT_REGION", "ap-southeast-2")
    config = RuntimeInvoker().client.meta.config
    terraform = (Path(__file__).resolve().parents[2] / "infra" / "workflow.tf").read_text()
    step_timeout = int(re.findall(r"\? (\d+) : 60", terraform)[0])
    assert 600 < config.read_timeout < step_timeout
    assert config.retries["total_max_attempts"] == 1


@pytest.mark.parametrize(("code", "retried"), [("ThrottlingException", True), ("AccessDeniedException", False)])
def test_only_an_unavailable_runtime_is_retried(monkeypatch: pytest.MonkeyPatch, code: str, retried: bool) -> None:
    from aml_workflow.invoke import ModelUnavailable, RuntimeInvoker
    from botocore.exceptions import ClientError

    class Client:
        def invoke_agent_runtime(self, **_: Any) -> Any:
            raise ClientError({"Error": {"Code": code, "Message": "no"}}, "InvokeAgentRuntime")

    monkeypatch.setenv("AML_RUNTIME_ARN_TRIAGE", "arn:aws:bedrock-agentcore:ap-southeast-2:000000000000:runtime/x")
    with pytest.raises(ModelUnavailable if retried else ClientError):
        RuntimeInvoker(Client())({"agent": "triage", "trace_id": "t"}, None)


# The SMR deadline belongs to the case system -------------------------------------------------------------------
def test_nothing_the_agents_do_moves_the_deadline() -> None:
    """The deadline comes from the case system's event and is never written back: not by a package, a redraft, a
    manual fallback or a decision (AUSTRAC's clock runs from when the bank forms its suspicion, not from the AI)."""
    from aml_shared import schemas

    for name in ("case-package", "draft", "findings", "verdict"):
        assert {"deadline_at", "terrorism_financing"}.isdisjoint(schemas.schema(name)["properties"]), name
    runs = (("mule_proof_case", {}), ("structuring_tp", {"agents_enabled": False}), ("ovs_escalate_terrorism", {}))
    for scenario, overrides in runs:
        s, a, ex, _t = waiting(scenario, flag_overrides=overrides)
        alert = s.bank.case_system.state.alerts[a["alert_id"]]
        before = (alert["deadline_at"], alert["terrorism_financing"])
        assert before == (a["deadline_at"], a["terrorism_financing"])
        s.decide(a["alert_id"], "escalate")
        assert (alert["deadline_at"], alert["terrorism_financing"]) == before
