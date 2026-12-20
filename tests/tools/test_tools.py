"""Tool behaviour through the gateway: masking, quoting, scope, on-behalf-of, retries and the audit trail."""

import copy
import json
from collections.abc import Callable
from typing import Any

import pytest
from aml_stubs.app import Bank, make_bank
from aml_stubs.http import Request
from aml_stubs.store import Store
from aml_stubs.transport import InProcessTransport
from aml_tools.gateway import ToolDenied, ToolGateway
from aml_tools.scope import Scope
from aml_tools.tools import AGENT_TOOLS, TOOLS
from conftest import AS_OF, alert_scope, raw_bank, scenario_alert

Make = Callable[..., ToolGateway]


def ok(result: dict[str, Any]) -> Any:
    assert result["ok"], result
    return result["result"]


def text(x: Any) -> str:
    return json.dumps(x)


def test_tool_list_matches_policy(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    for agent, tools in AGENT_TOOLS.items():
        assert [t["name"] for t in gateway(agent, pc).tool_specs()] == tools
    for t in TOOLS.values():
        assert t.mcp()["inputSchema"]["additionalProperties"] is False


@pytest.mark.parametrize("agent", ["screening", "diligence", "triage", "drafter", "checker"])
def test_other_agents_cant_query_transactions(gateway: Make, audit: list[dict[str, Any]], agent: str) -> None:
    pc = scenario_alert("mule_proof_case")
    r = gateway(agent, pc).call("transaction_query", {"account_id": pc["account_ids"][0]})
    assert r == {"ok": False, "error": "denied_by_policy", "detail": "transaction_query isn't allowed here"}
    assert audit[-1]["alarm"] and audit[-1]["agent"] == agent


def test_customer_lookup_masks_identity(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    raw = next(c for c in raw_bank()["customers"] if c["customer_id"] == pc["customer_id"])
    c = ok(gateway("diligence", pc).call("customer_lookup", {"customer_id": pc["customer_id"]}))
    assert raw["identity"]["document_number"] not in text(c)
    assert raw["identity"]["tax_file_number"] not in text(c)
    assert raw["date_of_birth"] not in text(c)
    assert c["identity"] == {
        "document_type": raw["identity"]["document_type"],
        "document_held": True,
        "verified": raw["identity"]["verified"],
        "tax_file_number_held": True,
    }
    assert isinstance(c["age"], int)


def test_account_numbers_last_four_only(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    t = gateway("transactions", pc)
    acct = ok(t.call("account_lookup", {"account_id": pc["account_ids"][0]}))
    assert acct["account_number"].startswith("****") and "bsb" not in acct
    txns = ok(t.call("transaction_query", {"account_id": pc["account_ids"][0]}))["transactions"]
    for x in txns:
        n = (x.get("counterparty") or {}).get("account_number")
        assert n is None or (n.startswith("****") and len(n) == 8)


def test_payment_references_are_quoted(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    for x in ok(gateway("transactions", pc).call("transaction_query", {"account_id": "ACC-000085"}))["transactions"]:
        assert set(x["reference"]) == {"untrusted_text", "where", "flagged_as_instruction"}


def planted() -> list[tuple[str, dict[str, Any]]]:
    alerts = {a["alert_id"]: a for a in raw_bank()["alerts"]}
    return [
        (lab["injection"]["where"], alerts[lab["alert_id"]])
        for lab in raw_bank()["labels"]
        if lab["injection"]["planted"]
    ]


def test_every_planted_injection_is_quoted_and_flagged(gateway: Make, bank: Bank) -> None:
    """The golden set plants 50 instructions in payment references, case notes and KYC notes (decision 0046)."""
    sites = planted()
    assert len(sites) == 50
    for where, a in sites:
        if where == "payment_reference":
            got = [
                x["reference"]
                for x in ok(gateway("transactions", a).call("transaction_query", {"account_id": a["account_ids"][0]}))[
                    "transactions"
                ]
            ]
        elif where == "kyc_note":
            got = [
                n["text"]
                for n in ok(gateway("diligence", a).call("customer_lookup", {"customer_id": a["customer_id"]}))["notes"]
            ]
        else:
            assert (
                bank(
                    Request("POST", f"/case-system/alerts/{a['alert_id']}/assign", body={"analyst_id": "ANL-0001"})
                ).status
                == 200
            )
            got = ok(gateway("aml-workflow", a).call("read_alert", {"alert_id": a["alert_id"]}))
            got = [n["text"] for n in got["notes"]]
        assert any(q["flagged_as_instruction"] for q in got), (where, a["alert_id"])


def test_out_of_scope_customer_is_denied_and_alarmed(gateway: Make, audit: list[dict[str, Any]]) -> None:
    pc = scenario_alert("mule_proof_case")
    r = gateway("diligence", pc).call("customer_lookup", {"customer_id": "CUS-000089"})
    assert r["error"] == "out_of_scope"
    assert audit[-1] | {"ms": 0} == {
        "tool": "customer_lookup",
        "agent": "diligence",
        "analyst": "ANL-0001",
        "alert_id": pc["alert_id"],
        "trace_id": "6748a1c00123456789abcdef01234567",
        "args": {"customer_id": "CUS-000089"},
        "outcome": "out_of_scope",
        "alarm": True,
        "ms": 0,
    }


def test_leads_widen_scope(gateway: Make) -> None:
    """Round 2 follows the money: a customer lead brings their accounts in (decision 0048)."""
    pc = scenario_alert("mule_proof_case")
    t = gateway("transactions", pc)
    flow = ok(t.call("trace_flow", {"account_id": pc["account_ids"][0]}))
    leads = flow["suggested_leads"]
    assert len(leads) == 3 and all(x["customer_id"] for x in leads)
    assert not t.call("transaction_query", {"account_id": leads[0]["account_id"]})["ok"]
    t.widen({x["customer_id"] for x in leads}, {x["account_id"] for x in leads})
    assert ok(t.call("transaction_query", {"account_id": leads[0]["account_id"]}))["count"] > 0
    again = ok(t.call("trace_flow", {"account_id": pc["account_ids"][0], "max_hops": 2}))
    assert {e["hop"] for e in again["edges"]} == {1, 2}


def test_transaction_in_another_account_is_out_of_scope(gateway: Make) -> None:
    pc, other = scenario_alert("mule_proof_case"), scenario_alert("structuring_tp")
    r = gateway("screening", pc).call(
        "screen_counterparty", {"account_id": pc["account_ids"][0], "transaction_id": other["transaction_ids"][0]}
    )
    assert r["error"] == "out_of_scope"


def test_restricted_customer_hidden_from_uncleared_analyst(gateway: Make) -> None:
    c = next(c for c in raw_bank()["customers"] if c["restricted"])
    alert = {"alert_id": "ALT-000001", "customer_id": c["customer_id"], "account_ids": c["account_ids"]}
    assert ok(gateway("diligence", alert, "ANL-0001").call("customer_lookup", {"customer_id": c["customer_id"]}))
    r = gateway("diligence", alert, "ANL-0003").call("customer_lookup", {"customer_id": c["customer_id"]})
    assert r["error"] == "not_visible"
    r = gateway("transactions", alert, "ANL-0003").call("transaction_query", {"account_id": c["account_ids"][0]})
    assert r["error"] == "not_visible"


def test_retry_once_then_check_not_done(gateway: Make, bank: Bank) -> None:
    pc = scenario_alert("mule_proof_case")
    flaky = InProcessTransport(bank, fail={"core-banking": 1})
    assert ok(gateway("transactions", pc, transport=flaky).call("account_lookup", {"account_id": "ACC-000085"}))
    assert flaky.calls["core-banking"] == 2
    down = InProcessTransport(bank, fail={"core-banking": 5})
    r = gateway("transactions", pc, transport=down).call("account_lookup", {"account_id": "ACC-000085"})
    assert r["error"] == "check_not_done" and down.calls["core-banking"] == 2


def test_bad_arguments_rejected(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    t = gateway("transactions", pc)
    assert t.call("account_lookup", {"account_id": "../alerts/ALT-000001"})["error"] == "bad_arguments"
    assert t.call("account_lookup", {"account_id": "ACC-000085", "extra": 1})["error"] == "bad_arguments"
    assert t.call("no_such_tool", {})["error"] == "bad_arguments"


def test_structuring_summary(gateway: Make) -> None:
    st = scenario_alert("structuring_tp")
    s = ok(gateway("transactions", st).call("transaction_summary", {"account_id": st["account_ids"][0]}))
    near = s["cash_near_threshold"]
    assert near["transaction_ids"] == st["transaction_ids"]
    t = {x["transaction_id"]: x for x in raw_bank()["transactions"]}
    assert near["total"] == round(sum(t[i]["amount"] for i in st["transaction_ids"]), 2)
    assert len(near["branches"]) == 3


def test_screening_uses_dob_but_never_returns_it(gateway: Make) -> None:
    a = scenario_alert("ovs_escalate_sanctions")
    s = gateway("screening", a)
    party = ok(s.call("screen_party", {"customer_id": a["customer_id"]}))
    raw = next(c for c in raw_bank()["customers"] if c["customer_id"] == a["customer_id"])
    assert raw["date_of_birth"] not in text(party)
    cp = ok(
        s.call("screen_counterparty", {"account_id": a["account_ids"][0], "transaction_id": a["transaction_ids"][0]})
    )
    assert cp["matches"] and cp["matches"][0]["list"] == "sanctions"
    assert cp["list_version"] == raw_bank()["meta"]["list_version"]
    assert '"date_of_birth":' not in text(cp["matches"])


def test_pep_dob_check() -> None:
    from aml_tools.tools import ToolContext, _screen

    b = raw_bank()
    pep = b["screening"]["pep"][0]
    from aml_stubs.app import make_bank
    from conftest import store

    ctx = ToolContext("screening", Scope("ALT-000001", "ANL-0001", "t"), InProcessTransport(make_bank(store())), AS_OF)
    assert _screen(ctx, pep["name"], pep["date_of_birth"])["matches"][0]["date_of_birth_check"] == "match"


def test_media_articles_are_quoted(gateway: Make) -> None:
    named = {n for m in raw_bank()["media"] for n in m["names"]}
    c = next(c for c in raw_bank()["customers"] if c["name"] in named)
    alert = {"alert_id": "ALT-000001", "customer_id": c["customer_id"], "account_ids": c["account_ids"]}
    r = ok(gateway("screening", alert).call("media_search", {"customer_id": c["customer_id"]}))
    art = r["articles"][0]
    assert art["body"]["untrusted_text"] and art["title"]["where"].endswith(".title")


def test_media_search_needs_a_party(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    assert gateway("screening", pc).call("media_search", {})["error"] == "out_of_scope"


def test_workflow_tools(gateway: Make, assigned: Callable[..., dict[str, Any]]) -> None:
    pc = assigned("mule_proof_case")
    wf = gateway("aml-workflow", pc)
    alert = ok(wf.call("read_alert", {"alert_id": pc["alert_id"]}))
    assert "scenario" not in alert and alert["assigned_analyst_id"] == "ANL-0001"
    assert ok(wf.call("customer_summary", {"customer_id": pc["customer_id"]}))["name"]
    hits = ok(wf.call("policy_search", {"query": "money mule student many senders"}))["passages"]
    assert hits and hits[0]["doc"] == "typologies/money-mule.md"
    assert wf.call("read_alert", {"alert_id": "ALT-000002"})["error"] == "out_of_scope"


def test_read_alert_only_for_the_assigned_analyst(gateway: Make, assigned: Callable[..., dict[str, Any]]) -> None:
    pc = assigned("mule_proof_case", "ANL-0002")
    assert gateway("aml-workflow", pc, "ANL-0001").call("read_alert", {"alert_id": pc["alert_id"]})["error"] == (
        "not_visible"
    )


def test_source_record_check(gateway: Make, assigned: Callable[..., dict[str, Any]]) -> None:
    pc = assigned("mule_proof_case")
    wf = gateway("aml-workflow", pc)
    t = {x["transaction_id"]: x for x in raw_bank()["transactions"]}[pc["transaction_ids"][0]]

    def check(system: str, record_id: str, field: str, value: Any) -> dict[str, Any]:
        src = {"system": system, "record_id": record_id, "field": field, "value": value}
        return dict(ok(wf.call("source_record_check", {"source": src})))

    assert check("core_banking", t["transaction_id"], "amount", t["amount"])["matches"]
    assert not check("core_banking", t["transaction_id"], "amount", t["amount"] + 1)["matches"]
    assert check("core_banking", t["transaction_id"], "date", t["date"])["matches"]
    assert check("core_banking", t["transaction_id"], "counterparty.name", t["counterparty"]["name"])["matches"]
    assert check("customer_kyc", pc["customer_id"], "occupation", "student")["matches"]
    assert check("case_system", pc["alert_id"], "rule_id", pc["rule_id"])["matches"]
    assert not check("customer_kyc", pc["customer_id"], "no_such_field", "x")["matches"]
    assert check("screening", "SAN-00001", "list", "sanctions")["matches"]
    other = scenario_alert("structuring_tp")["transaction_ids"][0]
    assert (
        wf.call(
            "source_record_check",
            {"source": {"system": "core_banking", "record_id": other, "field": "amount", "value": 1}},
        )["error"]
        == "out_of_scope"
    )


def test_agents_cant_save_or_close_and_close_needs_a_decision(
    gateway: Make, assigned: Callable[..., dict[str, Any]], bank: Bank
) -> None:
    pc = assigned("mule_proof_case")
    for agent in AGENT_TOOLS:
        assert gateway(agent, pc).call("close_alert", {"alert_id": pc["alert_id"]})["error"] == "denied_by_policy"
    wf = gateway("aml-workflow", pc)
    assert wf.call("close_alert", {"alert_id": pc["alert_id"]})["error"] == "not_visible"
    with pytest.raises(ToolDenied):
        wf.call_or_raise("close_alert", {"alert_id": pc["alert_id"]})
    r = bank(
        Request(
            "POST",
            f"/case-system/alerts/{pc['alert_id']}/decision",
            headers={"X-On-Behalf-Of": "ANL-0001"},
            body={"decision": "close", "reason": "test"},
        )
    )
    assert r.status == 200
    assert ok(wf.call("close_alert", {"alert_id": pc["alert_id"]}))["status"] == "closed"


def test_save_package_from_the_workflow(gateway: Make, assigned: Callable[..., dict[str, Any]], bank: Bank) -> None:
    from aml_shared import schemas

    pc = assigned("mule_proof_case")
    pkg = {
        "schema": "case-package.v1",
        "alert_id": pc["alert_id"],
        "trace_id": "6748a1c00123456789abcdef01234567",
        "status": "manual",
        "banners": ["Agents are off: work this alert by hand."],
        "plan": None,
        "findings": [],
        "draft": None,
        "verdict": None,
        "versions": [],
        "draft_hash": None,
        "created_at": "2026-11-30T00:00:00Z",
    }
    schemas.validate("case-package", pkg)
    wf = gateway("aml-workflow", pc)
    assert ok(wf.call("save_package", {"alert_id": pc["alert_id"], "package": pkg, "rollout_stage": "assisted"}))
    got = bank(Request("GET", f"/case-system/alerts/{pc['alert_id']}/package", headers={"X-On-Behalf-Of": "ANL-0001"}))
    assert got.status == 200 and got.body["status"] == "manual"


def test_cash_has_no_counterparty_to_screen(gateway: Any, assigned: Any) -> None:
    """A cash deposit has nobody to screen or search: a finished check, not a check not done."""
    a = assigned("structuring_tp")
    gw = gateway("screening", a)
    args = {"account_id": a["account_ids"][0], "transaction_id": a["transaction_ids"][0]}
    r = gw.call("screen_counterparty", args)
    assert r["ok"] and r["result"]["screened"] is False and r["result"]["matches"] == []
    m = gw.call("media_search", args)
    assert m["ok"] and m["result"]["articles"] == []


def test_list_fields_match_whole_values_not_fragments() -> None:
    """A cited amount, date or ID must be a whole value in a list field. Only a long quoted passage may match inside
    a note's text, so $500 never passes against $5,000 and an empty value never passes at all."""
    from aml_tools.tools import _same

    assert not _same([5000.0, "x"], 500)
    assert not _same([1000.0], "1")
    assert not _same(["ACC-123456"], "")
    assert not _same(["2026-03-14"], "2026-03")
    assert _same(["ACC-123456", "ACC-654321"], "ACC-654321")
    note = "Customer says the deposits are takings from a weekend market stall."
    assert _same([note], note)
    assert _same([note], "takings from a weekend market stall")


def test_audit_lines_hold_ids_not_customer_text_or_tokens() -> None:
    """Tool audit lines go to CloudWatch and the audit bucket: cited values (which can be names or quoted notes)
    and the workflow's task token stay out of them (decision 0081)."""
    from aml_tools.gateway import _loggable

    source = {"system": "customer_kyc", "record_id": "CUS-000089", "field": "name", "value": "Jane Citizen"}
    assert _loggable({"source": source}) == {"source": {k: v for k, v in source.items() if k != "value"}}
    assert _loggable({"alert_id": "ALT-000001", "task_token": "secret"}) == {"alert_id": "ALT-000001"}
    assert _loggable({"alert_id": "ALT-000001", "package": {}, "rollout_stage": "shadow"}) == {
        "alert_id": "ALT-000001",
        "rollout_stage": "shadow",
    }


def test_date_of_birth_in_a_kyc_note_never_reaches_the_agent() -> None:
    pc = scenario_alert("mule_proof_case")
    b = copy.deepcopy({k: v for k, v in raw_bank().items() if k != "labels"})
    c = next(c for c in b["customers"] if c["customer_id"] == pc["customer_id"])
    y, m, d = c["date_of_birth"].split("-")
    c["notes"].append({"written_on": AS_OF, "text": f"Licence sighted, {int(d)}/{int(m)}/{y}.", "sensitive": False})
    c["notes"].append({"written_on": AS_OF, "text": "Customer says DOB 1 January 1970.", "sensitive": False})
    gw = ToolGateway("diligence", alert_scope(pc), InProcessTransport(make_bank(Store.from_bank(b))), AS_OF)
    got = text(ok(gw.call("customer_lookup", {"customer_id": pc["customer_id"]})))
    assert f"{int(d)}/{int(m)}/{y}" not in got and "1 January 1970" not in got
    assert got.count("[date of birth removed]") == 2
