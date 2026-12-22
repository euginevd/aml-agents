"""Fast approvals (spec Assurance 5, decision 0100): an acceptance quicker than reading the draft opens a supervisor
check, after the decision has taken effect and without changing it."""

from typing import Any

import pytest
from aml_stubs.http import Request
from aml_stubs.local_workflow import LocalSystem
from aml_workflow import review
from conftest import scenario_alert, store

RUN = {"rollout_stage": "assisted", "review_words_per_minute": 240, "review_min_seconds": 60}


def pkg(outcome: str = "lodge", words: int = 400) -> dict[str, Any]:
    """A package whose draft and cited claim come to `words` words, plus an uncited claim that doesn't count."""
    body = [{"text": "word " * (words - 10), "factual": True, "finding_ids": ["F-1"]}]
    reasons = [{"text": "word " * 5, "factual": True, "finding_ids": ["F-1"]}]
    section = {"closure_rationale": body} if outcome == "close" else {"narrative": {"summary": body}}
    findings = [{"id": "F-1", "claim": "word " * 5}, {"id": "F-2", "claim": "word " * 500}]
    return {
        "draft": {"recommendation": {"outcome": outcome, "reasons": reasons}, **section},
        "findings": [{"findings": findings}],
    }


def decided(decision: str = "approve", opened: Any = "10:00:00", at: str = "10:30:00") -> dict[str, Any]:
    opened_at = f"2026-12-21T{opened}Z" if isinstance(opened, str) else opened
    return {"decision": decision, "opened_at": opened_at, "decided_at": f"2026-12-21T{at}Z"}


def test_needed_time_is_one_read_of_the_draft_and_the_claims_it_cites() -> None:
    assert review.words_to_read(pkg(words=400)) == 400
    out = review.assess(RUN, decided(at="10:01:40"), pkg(words=400))  # 400 words at 240 a minute is 100 seconds
    assert out == {"seconds_taken": 100.0, "seconds_needed": 100.0, "words": 400, "too_fast": False}
    fast = review.assess(RUN, decided(at="10:01:39"), pkg(words=400))
    assert fast and fast["too_fast"] is True


def test_a_short_closure_still_needs_the_minimum_time() -> None:
    short = review.assess(RUN, decided("close", at="10:00:59"), pkg("close", words=30))
    assert short and short["seconds_needed"] == 60 and short["too_fast"] is True
    enough = review.assess(RUN, decided("close", at="10:01:00"), pkg("close", words=30))
    assert enough and enough["too_fast"] is False


@pytest.mark.parametrize("opened", [None, 7, "not a time", "11:00:00"])
def test_no_usable_opening_time_counts_as_too_fast(opened: Any) -> None:
    out = review.assess(RUN, decided(opened=opened), pkg())
    assert out and out["seconds_taken"] is None and out["too_fast"] is True


def test_a_case_system_that_sends_no_opening_time_counts_as_too_fast() -> None:
    d = decided()
    del d["opened_at"]
    out = review.assess(RUN, d, pkg())
    assert out and out["too_fast"] is True


@pytest.mark.parametrize(
    "run,decision,package",
    [
        (RUN | {"rollout_stage": "shadow"}, "approve", pkg()),
        (RUN, "escalate", pkg("escalate")),
        (RUN, "reject", pkg()),
        (RUN, "close", pkg("lodge")),
        (RUN, "approve", None),
        (RUN, "close", {"draft": None, "findings": []}),
        ({"rollout_stage": "assisted"}, "approve", pkg()),
    ],
    ids=["shadow", "escalated", "rejected", "disagreed", "no package", "no draft", "older release"],
)
def test_only_accepted_drafts_are_timed(run: dict[str, Any], decision: str, package: Any) -> None:
    assert review.assess(run, decided(decision, at="10:00:01"), package) is None


# Through the workflow and the case system --------------------------------------------------------------------------
def started(scenario: str) -> tuple[LocalSystem, str, Any]:
    s = LocalSystem(store())
    alert_id = scenario_alert(scenario)["alert_id"]
    return s, alert_id, s.assign(alert_id)


def audit(s: LocalSystem) -> dict[str, Any]:
    return dict(s.docs.get(next(k for k in s.docs.keys("runs/") if k.endswith("audit.json"))))


def fast_approvals(s: LocalSystem) -> list[float]:
    return [m["FastApprovals"] for m in s.metrics if m["event"] == "decision"]


def test_a_fast_approval_stands_and_goes_to_a_supervisor() -> None:
    s, alert_id, ex = started("mule_proof_case")
    res = s.decide(alert_id, "approve", review_seconds=5)
    state = s.bank.case_system.state
    assert res.status == 200 and res.body["smr_reference"], "the SMR is ready at once"
    assert ex.status == "SUCCEEDED" and ex.output == {"alert_id": alert_id, "outcome": "approve"}
    assert state.alerts[alert_id]["status"] == "approved" and state.decisions[alert_id]["decision"] == "approve"
    check = state.checks[alert_id]
    assert check["status"] == "open" and check["analyst_id"] == "ANL-0001" and check["decision"] == "approve"
    assert check["seconds_taken"] < check["seconds_needed"]
    assert audit(s)["review"]["too_fast"] is True and audit(s)["decision"]["decision"] == "approve"
    assert fast_approvals(s) == [1.0]


def test_a_fast_closure_goes_to_a_supervisor_too() -> None:
    s, alert_id, ex = started("structuring_fp_carsale")
    s.decide(alert_id, "close", review_seconds=5)
    state = s.bank.case_system.state
    assert ex.output["outcome"] == "close" and state.alerts[alert_id]["status"] == "closed"
    assert state.checks[alert_id]["decision"] == "close" and fast_approvals(s) == [1.0]


@pytest.mark.parametrize("scenario,decision", [("mule_proof_case", "approve"), ("structuring_fp_carsale", "close")])
def test_a_proper_review_opens_no_check(scenario: str, decision: str) -> None:
    s, alert_id, _ex = started(scenario)
    s.decide(alert_id, decision)
    assert s.bank.case_system.state.checks == {} and fast_approvals(s) == [0.0]
    assert audit(s)["review"]["seconds_taken"] >= 1799 and audit(s)["review"]["too_fast"] is False


def test_approving_without_opening_the_draft_is_checked() -> None:
    s, alert_id, _ex = started("mule_proof_case")
    s.decide(alert_id, "approve", review_seconds=None)
    assert s.bank.case_system.state.checks[alert_id]["seconds_taken"] is None


def test_a_failed_check_request_keeps_the_decision_and_fails_loudly() -> None:
    s, alert_id, ex = started("mule_proof_case")
    s.transport.fail["case-system"] = 2  # the call and its retry
    res = s.decide(alert_id, "approve", review_seconds=5)
    state = s.bank.case_system.state
    assert res.status == 200 and alert_id in state.smrs and state.alerts[alert_id]["status"] == "approved"
    assert audit(s)["decision"]["decision"] == "approve" and audit(s)["review"]["too_fast"] is True
    assert ex.status == "FAILED" and ex.output["Error"] == "StepFailed", "the workflow-failures alarm fires"
    assert alert_id not in state.checks


def test_the_supervisor_reads_the_case_and_records_a_finding() -> None:
    s, alert_id, _ex = started("mule_proof_case")

    def sup(method: str, path: str, body: Any = None) -> Any:
        return s.bank(Request(method, f"/case-system{path}", {}, {"X-On-Behalf-Of": "SUP-0001"}, body))

    assert sup("GET", f"/alerts/{alert_id}/package").status == 403, "nothing to check yet"
    s.decide(alert_id, "approve", review_seconds=5)
    assert [c["alert_id"] for c in sup("GET", "/supervisor-checks").body["checks"]] == [alert_id]
    assert sup("GET", f"/alerts/{alert_id}/package").status == 200
    done = sup(
        "POST", f"/alerts/{alert_id}/supervisor-check/outcome", {"outcome": "follow_up", "note": "Talk it over."}
    )
    assert done.status == 200 and done.body["supervisor_id"] == "SUP-0001" and done.body["status"] == "done"
    state = s.bank.case_system.state
    assert state.decisions[alert_id]["decision"] == "approve" and state.alerts[alert_id]["status"] == "approved"
