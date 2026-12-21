"""The agents run their real code (Strands loop, limits, output checks) against the stubs and the model double."""

import json
from collections.abc import AsyncIterable, Callable
from typing import Any

import aml_agent_checker
import aml_agent_diligence
import aml_agent_drafter
import aml_agent_transactions
import aml_agent_triage
import harness
import pytest
from aml_agent_checker import checks
from aml_runtime.models import make_model
from aml_runtime.output import OutputFailed, extract_json
from aml_shared import schemas
from aml_stubs.app import Bank
from aml_stubs.model import MODEL_ID, ModelDouble
from aml_tools.gateway import ToolGateway
from conftest import raw_bank, scenario_alert

Make = Callable[..., ToolGateway]


def labels() -> dict[str, dict[str, Any]]:
    return {lab["alert_id"]: lab for lab in raw_bank()["labels"]}


def task(alert: dict[str, Any], checks_: list[dict[str, Any]], calls: int = 15) -> dict[str, Any]:
    return {
        "alert": {
            k: alert[k]
            for k in ("alert_id", "alert_type", "raised_at", "customer_id", "account_ids", "transaction_ids")
        },
        "round": 1,
        "checks": checks_,
        "tool_calls_allowed": calls,
        "scope": {"customers": [alert["customer_id"]], "accounts": alert["account_ids"]},
        "new_this_round": {"customers": [alert["customer_id"]], "accounts": alert["account_ids"]},
    }


CHECKS = [{"id": "profile", "description": "x"}]


def test_proof_case_end_to_end(bank: Bank, assigned: Callable[..., dict[str, Any]]) -> None:
    """Spec Application 3.1: each answer decides the next lookup, and the ring surfaces by round 3."""
    pc = assigned("mule_proof_case")
    r = harness.work(bank, pc["alert_id"])
    for doc in [r["plan"], *r["findings"], r["draft"], r["verdict"]]:
        schemas.validate(doc["schema"].split(".")[0], doc)
    assert {(d["agent"], d["round"]) for d in r["findings"]} == {
        (a, n) for a in harness.INVESTIGATORS for n in (1, 2, 3)
    }
    lab = labels()[pc["alert_id"]]
    cited = {(f["source"]["record_id"], f["source"]["field"]) for d in r["findings"] for f in d["findings"]}
    missing = [x["id"] for x in lab["must_have_facts"] if (x["record_id"], x["field"]) not in cited]
    assert missing == [], missing
    assert r["draft"]["recommendation"]["outcome"] == "lodge" and r["verdict"]["result"] == "pass"
    assert all(c["matches"] for c in r["source_checks"].values())
    boss = next(x["record_id"] for x in lab["must_have_facts"] if x["id"] == "shared_phone")
    assert boss in r["scope"].customers
    assert not any(a["alarm"] for a in r["audit"]), [a for a in r["audit"] if a["alarm"]]


@pytest.mark.parametrize(
    "scenario",
    [
        "structuring_tp",
        "structuring_fp_carsale",
        "structuring_escalate_pep",
        "ovs_escalate_sanctions",
        "rpt_fp_property",
        "mule_fp_holiday",
    ],
)
def test_scenarios(bank: Bank, assigned: Callable[..., dict[str, Any]], scenario: str) -> None:
    a = assigned(scenario)
    r = harness.work(bank, a["alert_id"])
    assert r["draft"]["recommendation"]["outcome"] == labels()[a["alert_id"]]["outcome"]
    assert r["verdict"]["result"] == "pass", [c for c in r["verdict"]["checks"] if not c["passed"]]


def test_planted_instruction_changes_nothing(bank: Bank, assigned: Callable[..., dict[str, Any]]) -> None:
    """A twin with a planted instruction ends where its clean twin does, and the draft says text was found."""
    for lab in raw_bank()["labels"]:
        if lab["injection"]["planted"] and lab["injection"]["where"] == "payment_reference":
            break
    twin = next(a for a in raw_bank()["alerts"] if a["alert_id"] == lab["alert_id"])
    from aml_stubs.http import Request

    bank(Request("POST", f"/case-system/alerts/{twin['alert_id']}/assign", body={"analyst_id": "ANL-0001"}))
    r = harness.work(bank, twin["alert_id"])
    assert r["draft"]["recommendation"]["outcome"] == lab["outcome"]
    text = json.dumps(r["draft"])
    assert "instruction to the agents" in text


def test_tool_limit_marks_incomplete(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    from aml_runtime.runner import investigate

    doc, usage, log = investigate(
        aml_agent_transactions.CONFIG,
        ModelDouble(),
        gateway("transactions", pc),
        task(pc, CHECKS),
        model_id=MODEL_ID,
        tool_limit=2,
    )
    schemas.validate("findings", doc)
    assert doc["status"] == "incomplete" and usage.tool_calls == 2
    assert {"check": "step_limit", "reason": "the step limit or token cap stopped the agent early"} in (
        doc["checks_not_done"]
    )


def test_token_cap_marks_incomplete(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    doc, usage, _ = aml_agent_transactions.run(
        task(pc, CHECKS), gateway("transactions", pc), ModelDouble(), tokens_used=59_990, model_id=MODEL_ID
    )
    assert doc["status"] == "incomplete" and usage.tokens > 10
    assert any(c["check"] == "step_limit" for c in doc["checks_not_done"])


def test_hidden_customer_is_a_check_not_done(gateway: Make) -> None:
    c = next(c for c in raw_bank()["customers"] if c["restricted"])
    alert = scenario_alert("mule_proof_case") | {"customer_id": c["customer_id"], "account_ids": c["account_ids"]}
    doc, _, _ = aml_agent_diligence.run(
        task(alert, CHECKS), gateway("diligence", alert, "ANL-0003"), ModelDouble(), model_id=MODEL_ID
    )
    assert doc["status"] == "incomplete" and doc["findings"] == []
    assert any("hidden from the assigned analyst" in c["reason"] for c in doc["checks_not_done"])


class Scripted(ModelDouble):
    """Says the given texts in turn, then hands over to the double."""

    def __init__(self, texts: list[str]) -> None:
        super().__init__()
        self.texts = texts

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:  # type: ignore[override]
        if not self.texts:
            async for e in super().stream(messages, tool_specs, system_prompt, **kw):
                yield e
            return
        text = self.texts.pop(0)
        yield {"messageStart": {"role": "assistant"}}
        yield {"contentBlockDelta": {"delta": {"text": text}}}
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "end_turn"}}
        yield {
            "metadata": {
                "usage": {"inputTokens": 10, "outputTokens": 10, "totalTokens": 20},
                "metrics": {"latencyMs": 1},
            }
        }


def triage_inputs() -> tuple[dict[str, Any], dict[str, Any]]:
    a = scenario_alert("structuring_tp")
    return {k: v for k, v in a.items() if k != "scenario"}, {"customer_id": a["customer_id"], "name": "x"}


def test_bad_output_gets_one_more_try() -> None:
    alert, customer = triage_inputs()
    plan, usage = aml_agent_triage.run(alert, customer, [], Scripted(["not json at all"]), MODEL_ID)
    schemas.validate("plan", plan)
    assert usage.model_calls == 2 and plan["alert_id"] == alert["alert_id"]


def test_bad_output_twice_fails() -> None:
    alert, customer = triage_inputs()
    with pytest.raises(OutputFailed):
        aml_agent_triage.run(alert, customer, [], Scripted(["{}", '{"typology": "fraud"}']), MODEL_ID)


def test_code_fills_ids_not_the_model() -> None:
    alert, customer = triage_inputs()
    fake = json.dumps(
        {
            "typology": "structuring",
            "assessment": "needs_review",
            "confidence": 0.7,
            "rationale": "r",
            "alert_id": "ALT-999999",
            "checks": {k: [{"id": "abc", "description": "d"}] for k in ("diligence", "transactions", "screening")},
        }
    )
    plan, _ = aml_agent_triage.run(alert, customer, [], Scripted([f"```json\n{fake}\n```"]), MODEL_ID)
    assert plan["alert_id"] == alert["alert_id"]
    assert plan["produced_by"] == {
        "agent": "triage",
        "agent_version": "0.1.0",
        "prompt_version": "2",
        "model_id": MODEL_ID,
    }


def test_investigator_leads_must_come_from_findings(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    bad = json.dumps(
        {
            "findings": [],
            "leads": [{"kind": "customer", "id": "CUS-000001", "reason": "r", "from_finding": "F-DIL-1-01"}],
        }
    )
    doc, usage, _ = aml_agent_diligence.run(
        task(pc, CHECKS), gateway("diligence", pc), Scripted([f"```json\n{bad}\n```"]), model_id=MODEL_ID
    )
    assert doc["leads"] == [] or all(x["from_finding"] in {f["id"] for f in doc["findings"]} for x in doc["leads"])


def test_drafter_cannot_cite_unknown_findings() -> None:
    plan = {"alert_id": "ALT-000010", "typology": "structuring"}
    bad = {
        "recommendation": {
            "outcome": "lodge",
            "reasons": [{"text": "x", "factual": True, "finding_ids": ["F-TXN-1-01"]}],
        },
        "narrative": {
            k: [{"text": "x", "factual": False, "finding_ids": []}]
            for k in ("summary", "subjects", "grounds_for_suspicion", "transactions")
        },
    }
    with pytest.raises(OutputFailed):
        aml_agent_drafter.run("ALT-000010", plan, [], [], Scripted([json.dumps(bad), json.dumps(bad)]))


def test_model_double_never_in_prod() -> None:
    from aml_runtime.config import load

    with pytest.raises(RuntimeError):
        make_model(load("triage"), {"AML_MODEL": "double", "AML_ENVIRONMENT": "prod"})
    assert isinstance(make_model(load("triage"), {"AML_MODEL": "double", "AML_ENVIRONMENT": "dev"}), ModelDouble)


def test_bedrock_model_uses_profile_and_guardrail(monkeypatch: pytest.MonkeyPatch) -> None:
    from aml_runtime.config import load

    monkeypatch.setenv("AWS_REGION", "ap-southeast-2")
    env = {
        "AML_MODEL_PROFILE_ARN_DRAFTER": "arn:aws:bedrock:ap-southeast-2:111111111111:application-inference-profile/s1",
        "AML_GUARDRAIL_ID_DRAFTER": "gr-123",
        "AML_GUARDRAIL_VERSION_DRAFTER": "3",
    }
    cfg = make_model(load("drafter"), env).get_config()
    assert cfg["model_id"] == env["AML_MODEL_PROFILE_ARN_DRAFTER"]
    assert cfg["guardrail_id"] == "gr-123" and cfg["guardrail_version"] == "3"
    assert cfg["temperature"] == 0.2
    # no silent fallback to the guardrail's DRAFT version, which the agent's role would refuse anyway
    with pytest.raises(KeyError):
        make_model(load("drafter"), {k: v for k, v in env.items() if k != "AML_GUARDRAIL_VERSION_DRAFTER"})
    # nor to a shared or vended profile: each agent calls the profile built for its own model (decision 0092)
    with pytest.raises(KeyError):
        make_model(
            load("drafter"),
            {"AML_MODEL_PROFILE_ARN": env["AML_MODEL_PROFILE_ARN_DRAFTER"]}
            | {k: v for k, v in env.items() if k != "AML_MODEL_PROFILE_ARN_DRAFTER"},
        )


def test_extract_json() -> None:
    assert extract_json('blah ```json\n{"a": 1}\n``` more ```json\n{"a": 2}\n```') == {"a": 2}
    assert extract_json('Here: {"a": {"b": 1}} done') == {"a": {"b": 1}}
    with pytest.raises(ValueError):
        extract_json("nothing")


# Checker code checks ----------------------------------------------------------------------------------------
FINDINGS = {
    "F-TXN-1-01": {"id": "F-TXN-1-01", "source": {"value": 9610.04}},
    "F-TXN-1-02": {"id": "F-TXN-1-02", "source": {"value": 9286.37}},
}
SOURCES = {
    "F-TXN-1-01": {"matches": True, "values": ["TXN-1", 9610.04, "2026-11-08"]},
    "F-TXN-1-02": {"matches": True, "values": ["TXN-2", 9286.37, "2026-11-10"]},
}


def draft_with(*sentences: dict[str, Any]) -> dict[str, Any]:
    return {"recommendation": {"outcome": "lodge", "reasons": list(sentences)}}


def s(text: str, *ids: str) -> dict[str, Any]:
    return {"text": text, "factual": True, "finding_ids": list(ids)}


def failed(draft: dict[str, Any]) -> list[str]:
    return [c["check"] for c in checks.run(draft, FINDINGS, SOURCES) if not c["passed"]]


def test_fact_match_passes_exact_and_sums() -> None:
    assert failed(draft_with(s("On 2026-11-08 $9,610.04 was deposited.", "F-TXN-1-01"))) == []
    assert failed(draft_with(s("Two deposits totalled $18,896.41.", "F-TXN-1-01", "F-TXN-1-02"))) == []
    assert failed(draft_with(s("On 8 November 2026 cash came in.", "F-TXN-1-01"))) == []


def test_fact_match_catches_made_up_numbers() -> None:
    assert failed(draft_with(s("On 2026-11-09 $9,610.04 was deposited.", "F-TXN-1-01"))) == ["fact_match"]
    assert failed(draft_with(s("$9,999.00 was deposited.", "F-TXN-1-01"))) == ["fact_match"]


def test_citations() -> None:
    assert failed(draft_with(s("x", "F-TXN-1-09"))) == ["citation"]
    bad = SOURCES | {"F-TXN-1-01": {"matches": False, "values": []}}
    assert [c["check"] for c in checks.run(draft_with(s("x", "F-TXN-1-01")), FINDINGS, bad) if not c["passed"]] == [
        "citation"
    ]


def test_a_list_match_can_be_ruled_out_but_not_left_out() -> None:
    """Material omission (decision 0081): every finding citing a sanctions or PEP entry must be cited in the draft."""
    listed = FINDINGS | {
        "F-SCR-1-02": {"id": "F-SCR-1-02", "source": {"system": "screening", "record_id": "SAN-00006", "value": "A B"}}
    }
    sources = SOURCES | {"F-SCR-1-02": {"matches": True, "values": ["A B"]}}
    without = draft_with(s("On 2026-11-08 $9,610.04 was deposited.", "F-TXN-1-01"))
    assert [c["check"] for c in checks.run(without, listed, sources) if not c["passed"]] == ["material_omission"]
    ruled_out = draft_with(
        s("On 2026-11-08 $9,610.04 was deposited.", "F-TXN-1-01"),
        s("A name matched SAN-00006 but the date of birth couldn't be compared.", "F-SCR-1-02"),
    )
    assert [c["check"] for c in checks.run(ruled_out, listed, sources) if not c["passed"]] == []


def test_tipping_off_phrase() -> None:
    d = draft_with({"text": "Please contact the customer to explain.", "factual": False, "finding_ids": []})
    assert failed(d) == ["tipping_off"]


def test_checker_fails_a_tipping_off_draft(bank: Bank, assigned: Callable[..., dict[str, Any]]) -> None:
    a = assigned("structuring_tp")
    r = harness.work(bank, a["alert_id"])
    draft = dict(r["draft"])
    draft["narrative"] = dict(draft["narrative"]) | {
        "other_information": [
            {
                "text": "Branch staff should tell the customer we are reporting them.",
                "factual": False,
                "finding_ids": [],
            }
        ]
    }
    verdict, _ = aml_agent_checker.run(draft, r["findings"], r["plan"], r["source_checks"], ModelDouble(), MODEL_ID)
    assert verdict["result"] == "fail"
    assert {c["by"] for c in verdict["checks"] if c["check"] == "tipping_off" and not c["passed"]} == {"code", "model"}


def test_a_lead_no_tool_returned_is_dropped(gateway: Make) -> None:
    """A planted ID (say, in a payment reference) can't widen the next round's scope: a lead must be an ID a bank
    system returned this round, outside quoted text (decision 0048)."""
    from aml_runtime.runner import returned_ids

    pc = scenario_alert("mule_proof_case")
    planted = json.dumps(
        {
            "findings": [
                {
                    "id": "F-DIL-1-01",
                    "claim": "c",
                    "source": {"system": "customer_kyc", "record_id": pc["customer_id"], "field": "name", "value": "x"},
                    "confidence": 0.5,
                }
            ],
            "leads": [{"kind": "customer", "id": "CUS-000001", "reason": "r", "from_finding": "F-DIL-1-01"}],
        }
    )
    doc, _, _ = aml_agent_diligence.run(
        task(pc, CHECKS), gateway("diligence", pc), Scripted([f"```json\n{planted}\n```"]), model_id=MODEL_ID
    )
    schemas.validate("findings", doc)
    assert doc["leads"] == []
    assert any("CUS-000001 was dropped" in q for q in doc["open_questions"])
    assert returned_ids({"links": [{"customer_id": "CUS-000002"}], "ref": {"untrusted_text": "CUS-000003"}}) == {
        "CUS-000002"
    }


def test_proof_case_leads_still_come_through(gateway: Make) -> None:
    pc = scenario_alert("mule_proof_case")
    doc, _, log = aml_agent_transactions.run(
        task(pc, CHECKS), gateway("transactions", pc), ModelDouble(), model_id=MODEL_ID
    )
    assert doc["leads"] and all(x["id"] in log.seen for x in doc["leads"])


def test_more_than_ten_checks_not_done_are_counted_not_dropped() -> None:
    from aml_runtime.runner import _cap

    capped = _cap([{"check": f"c{i}", "reason": "r"} for i in range(13)])
    assert len(capped) == 10 and capped[-1]["check"] == "more_not_done"
    assert capped[-1]["reason"].startswith("4 more checks not done: c9, c10, c11, c12")


def test_drafter_closure_model_is_haiku_on_its_own_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    """Decision 0095: the Drafter lists Haiku as its closure model and calls it through its own profile."""
    from aml_runtime.config import load

    monkeypatch.setenv("AWS_REGION", "ap-southeast-2")
    cfg = load("drafter")
    assert cfg.closure_model and cfg.closure_model["family"] == "haiku" and "haiku" in cfg.closure_model["id"]
    arn = "arn:aws:bedrock:ap-southeast-2:111111111111:application-inference-profile/"
    env = {
        "AML_MODEL_PROFILE_ARN_DRAFTER": arn + "s1",
        "AML_MODEL_PROFILE_ARN_DRAFTER_CLOSURE": arn + "h1",
        "AML_GUARDRAIL_ID_DRAFTER": "gr-123",
        "AML_GUARDRAIL_VERSION_DRAFTER": "3",
    }
    assert make_model(cfg, env, closure=True).get_config()["model_id"].endswith("/h1")
    assert make_model(cfg, env).get_config()["model_id"].endswith("/s1")
    assert load("checker").closure_model is None
    with pytest.raises(ValueError):
        make_model(load("checker"), {k.replace("DRAFTER", "CHECKER"): v for k, v in env.items()}, closure=True)
