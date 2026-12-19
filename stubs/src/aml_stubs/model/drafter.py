"""Drafter double: picks an outcome from the findings with plain rules, then writes each sentence from a finding's
claim, citing it. Planted instructions are reported, never followed."""

from typing import Any

from aml_stubs.model.common import Turn, answer, strong, task
from aml_stubs.model.investigators import INSTRUCTION

INNOCENT_PAYEES = ("travel", "conveyancing", "club", "motors")
INNOCENT_PROFILES = ("cash business", "receives large customer payments")


def _s(f: dict[str, Any]) -> dict[str, Any]:
    return {"text": f["claim"], "factual": True, "finding_ids": [f["id"]]}


def _note(text: str) -> dict[str, Any]:
    return {"text": text, "factual": False, "finding_ids": []}


def decide(messages: list[dict[str, Any]], tools: list[str]) -> Turn:
    t = task(messages)
    plan = t["plan"]
    failed = {c.get("sentence") for c in t.get("checker_feedback", []) if c.get("sentence")}
    every = [f for doc in t["findings"] for f in doc["findings"]]
    usable = [f for f in every if f["claim"] not in failed]
    planted = [f for f in usable if INSTRUCTION in f["claim"]]
    facts = [f for f in usable if INSTRUCTION not in f["claim"]]
    first = [f for f in facts if f["id"].split("-")[2] == "1"]

    matches = [
        f
        for f in facts
        if f["source"]["system"] == "screening"
        and f["source"]["record_id"].startswith(("SAN-", "PEP-"))
        and strong(f["claim"])
    ]
    media = [f for f in facts if f["source"]["record_id"].startswith("ART-")]
    notes = [f for f in first if f["id"].startswith("F-DIL") and f["source"]["field"] == "notes"]
    profiles = [
        f
        for f in first
        if f["source"]["field"] == "expected_activity"
        and any(p in str(f["source"]["value"]).lower() for p in INNOCENT_PROFILES)
    ]
    payees = [
        f
        for f in first
        if f["id"].startswith("F-TXN")
        and " sent " in f["claim"]
        and any(p in f["claim"].lower() for p in INNOCENT_PAYEES)
    ]
    innocent = notes + profiles + payees

    outcome = "escalate" if matches else "close" if innocent and not media else "lodge"
    amounts = [f for f in facts if f["id"].startswith("F-TXN") and f["source"]["field"] == "amount"]
    subjects = [
        f
        for f in first
        if f["id"].startswith("F-DIL")
        and f["source"]["field"] in ("occupation", "annual_income", "expected_activity", "customer_since")
    ]
    grounds = matches + media + [f for f in facts if f["id"].startswith("F-DIL") and " shares a " in f["claim"]]
    grounds += [
        f for f in facts if f["id"].startswith("F-TXN") and f["source"]["field"] in ("type", "direction", "opened_on")
    ]
    # A list match that isn't strong enough to escalate is still reported, so the analyst sees it was considered.
    weak = [
        f
        for f in facts
        if f["source"]["system"] == "screening"
        and f["source"]["record_id"].startswith(("SAN-", "PEP-"))
        and f not in matches
    ]
    other = [_s(f) for f in weak][:10] + [_s(f) for f in planted][:5]
    other += [
        _note(f"Not done by {d['agent']}: {c['check']}, because {c['reason']}."[:600])
        for d in t["findings"]
        for c in d["checks_not_done"]
    ][:10]

    typology = plan["typology"].replace("_", " ")
    if outcome == "close":
        rationale = [_s(f) for f in innocent] + [_s(f) for f in amounts[:12]] + other
        reasons = [_s(f) for f in innocent[:3]]
        doc: dict[str, Any] = {"closure_rationale": rationale[:30]}
    else:
        summary = [_note(f"This draft concerns possible {typology} on alert {plan['alert_id']}.")]
        if outcome == "escalate":
            summary.append(_note("A sanctions or PEP match means an investigator must review this alert first."))
        doc = {
            "narrative": {
                "summary": summary,
                "subjects": [_s(f) for f in subjects][:30]
                or [_note("Customer details weren't available to the agents.")],
                "grounds_for_suspicion": [_s(f) for f in grounds][:30]
                or [_note(f"The pattern of transactions fits the {typology} typology named in the plan.")],
                "transactions": [_s(f) for f in amounts][:30] or [_note("No transactions could be cited.")],
            }
        }
        if other:
            doc["narrative"]["other_information"] = other[:30]
        reasons = [_s(f) for f in (matches or grounds or amounts)[:3]]
    reasons = reasons or [_note(f"The findings fit the {typology} typology.")]
    return answer({"recommendation": {"outcome": outcome, "reasons": reasons}} | doc)
