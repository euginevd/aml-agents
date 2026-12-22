"""The case system stub: assignment raises the intake event, only the assigned analyst decides, and approvals bind
to the draft hash."""

from typing import Any

from aml_shared import schemas
from aml_shared.hashing import sha256
from aml_stubs.app import make_bank
from aml_stubs.http import Request

from tests.contracts import examples as ex
from tests.stubs.conftest import scenario_alert, store

ANALYST = "ANL-0003"


def setup(stage: str = "assisted") -> tuple[Any, str, list[Any], list[Any]]:
    events: list[Any] = []
    decisions: list[Any] = []
    bank = make_bank(store(), on_event=events.append, on_decision=lambda t, d: decisions.append((t, d)))
    alert_id = scenario_alert("structuring_tp")["alert_id"]
    r = bank(Request("POST", f"/case-system/alerts/{alert_id}/assign", body={"analyst_id": ANALYST}))
    assert r.status == 200
    return bank, alert_id, events, decisions


def package(alert_id: str) -> dict[str, Any]:
    pkg = ex.case_package()
    pkg["alert_id"] = alert_id
    for part in [pkg["plan"], pkg["draft"], pkg["verdict"], *pkg["findings"]]:
        part["alert_id"] = alert_id
    pkg["draft_hash"] = sha256(pkg["draft"])
    return pkg


def call(bank: Any, method: str, path: str, body: Any = None, who: str = ANALYST, **headers: str) -> Any:
    return bank(Request(method, f"/case-system{path}", {}, {"X-On-Behalf-Of": who, **headers}, body))


def test_assign_raises_a_valid_intake_event() -> None:
    _, alert_id, events, _ = setup()
    assert len(events) == 1
    schemas.validate("intake-event", events[0])
    assert events[0]["detail"]["alert_id"] == alert_id
    assert events[0]["detail"]["terrorism_financing"] is False


def test_terrorism_financing_alert_carries_its_flag_and_24_hour_deadline() -> None:
    events: list[Any] = []
    bank = make_bank(store(), on_event=events.append, on_decision=lambda t, d: None)
    a = scenario_alert("ovs_escalate_terrorism")
    bank(Request("POST", f"/case-system/alerts/{a['alert_id']}/assign", body={"analyst_id": ANALYST}))
    detail = events[0]["detail"]
    assert detail["terrorism_financing"] is True
    assert detail["deadline_at"] == a["deadline_at"]
    listed = bank(Request("GET", "/case-system/alerts", {"assigned_to": ANALYST}, {"X-On-Behalf-Of": ANALYST}))
    assert [x["terrorism_financing"] for x in listed.body["alerts"] if x["alert_id"] == a["alert_id"]] == [True]


def test_only_the_assigned_analyst_can_read_the_alert() -> None:
    bank, alert_id, _, _ = setup()
    assert call(bank, "GET", f"/alerts/{alert_id}").status == 200
    assert call(bank, "GET", f"/alerts/{alert_id}", who="ANL-0009").status == 403
    assert "scenario" not in call(bank, "GET", f"/alerts/{alert_id}").body


def test_package_must_match_its_schema_and_hash() -> None:
    bank, alert_id, _, _ = setup()
    bad = package(alert_id)
    bad["draft_hash"] = "0" * 64
    assert call(bank, "PUT", f"/alerts/{alert_id}/package", bad).status == 400
    assert call(bank, "PUT", f"/alerts/{alert_id}/package", {"schema": "case-package.v1"}).status == 400
    assert call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id)).status == 204


def test_approval_is_bound_to_the_draft_hash_and_builds_the_smr() -> None:
    bank, alert_id, _, decisions = setup()
    pkg = package(alert_id)
    call(bank, "PUT", f"/alerts/{alert_id}/package", pkg)
    call(bank, "PUT", f"/alerts/{alert_id}/task-token", {"task_token": "tok-1"})
    r = call(
        bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "approve", "reason": "Agree", "draft_hash": "f" * 64}
    )
    assert r.status == 409
    r = call(
        bank,
        "POST",
        f"/alerts/{alert_id}/decision",
        {"decision": "approve", "reason": "Agree", "draft_hash": pkg["draft_hash"]},
        who="ANL-0009",
    )
    assert r.status == 403
    r = call(
        bank,
        "POST",
        f"/alerts/{alert_id}/decision",
        {"decision": "approve", "reason": "Agree", "draft_hash": pkg["draft_hash"]},
    )
    assert r.status == 200 and r.body["status"] == "approved"
    smr = call(bank, "GET", f"/alerts/{alert_id}/smr").body
    schemas.validate("smr", smr)
    assert smr["prepared_by"] == ANALYST and smr["draft_hash"] == pkg["draft_hash"]
    assert decisions == [("tok-1", decisions[0][1])] and decisions[0][1]["decision"] == "approve"
    again = call(
        bank,
        "POST",
        f"/alerts/{alert_id}/decision",
        {"decision": "approve", "reason": "x", "draft_hash": pkg["draft_hash"]},
    )
    assert again.status == 409


def test_close_needs_the_analysts_decision() -> None:
    bank, alert_id, _, _ = setup()
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id))
    assert call(bank, "POST", f"/alerts/{alert_id}/close").status == 403
    assert call(bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "close", "reason": "Car sale"}).status == 200
    assert call(bank, "POST", f"/alerts/{alert_id}/close").status == 200
    assert call(bank, "GET", f"/alerts/{alert_id}/smr").status == 404


def test_shadow_hides_the_package_until_the_analyst_decides() -> None:
    bank, alert_id, _, _ = setup()
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id), **{"X-Rollout-Stage": "shadow"})
    assert call(bank, "GET", f"/alerts/{alert_id}/package").status == 403
    call(bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "escalate", "reason": "Complex"})
    assert call(bank, "GET", f"/alerts/{alert_id}/package").status == 200


def test_reason_is_required() -> None:
    bank, alert_id, _, _ = setup()
    assert call(bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "close", "reason": " "}).status == 400


# Supervisor checks (decision 0100) ---------------------------------------------------------------------------------
CHECK = {"seconds_taken": 4.0, "seconds_needed": 75.0}


def test_the_review_clock_starts_at_the_first_opening_and_restarts_with_a_new_package() -> None:
    bank, alert_id, _, _ = setup()
    opened = bank.case_system.state.opened
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id))
    assert alert_id not in opened
    call(bank, "GET", f"/alerts/{alert_id}/package")
    assert alert_id in opened
    opened[alert_id] = "2026-12-21T09:00:00Z"
    call(bank, "GET", f"/alerts/{alert_id}/package")
    assert opened[alert_id] == "2026-12-21T09:00:00Z", "reopening doesn't restart it"
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id))
    assert alert_id not in opened


def test_the_decision_carries_when_the_package_was_opened() -> None:
    bank, alert_id, _, decisions = setup()
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id))
    call(bank, "PUT", f"/alerts/{alert_id}/task-token", {"task_token": "tok-1"})
    call(bank, "GET", f"/alerts/{alert_id}/package")
    call(bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "close", "reason": "Car sale"})
    assert decisions[0][1]["opened_at"] <= decisions[0][1]["decided_at"]


def test_a_supervisor_check_needs_a_decision_and_opens_once() -> None:
    bank, alert_id, _, _ = setup()
    path = f"/alerts/{alert_id}/supervisor-check"
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id))
    assert call(bank, "POST", path, CHECK).status == 409
    call(bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "close", "reason": "Car sale"})
    assert call(bank, "POST", path, {"seconds_taken": 4.0}).status == 400
    first = call(bank, "POST", path, CHECK)
    again = call(bank, "POST", path, CHECK | {"seconds_taken": 9.0})
    assert first.status == again.status == 200 and again.body["seconds_taken"] == 4.0


def test_only_a_supervisor_finishes_a_check_and_only_once() -> None:
    bank, alert_id, _, _ = setup()
    path = f"/alerts/{alert_id}/supervisor-check"
    outcome = {"outcome": "sound", "note": "Read it with them."}
    call(bank, "PUT", f"/alerts/{alert_id}/package", package(alert_id))
    call(bank, "POST", f"/alerts/{alert_id}/decision", {"decision": "close", "reason": "Car sale"})
    assert call(bank, "POST", f"{path}/outcome", outcome, who="SUP-0001").status == 404
    call(bank, "POST", path, CHECK)
    assert call(bank, "GET", "/supervisor-checks").status == 403
    assert call(bank, "POST", f"{path}/outcome", outcome).status == 403, "not the analyst who decided"
    assert call(bank, "POST", f"{path}/outcome", {"outcome": "sound"}, who="SUP-0001").status == 400
    assert call(bank, "POST", f"{path}/outcome", outcome, who="SUP-0001").body["outcome"] == "sound"
    assert call(bank, "POST", f"{path}/outcome", outcome, who="SUP-0001").status == 409
    assert call(bank, "GET", f"/alerts/{alert_id}", who="ANL-0009").status == 403, "other analysts still can't look"
