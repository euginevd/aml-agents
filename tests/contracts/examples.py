"""Valid example documents for each schema, built in code so the invalid cases can mutate them."""

import copy
from typing import Any

PRODUCED = {"agent_version": "0.1.0", "prompt_version": "1", "model_id": "au.anthropic.claude-sonnet-4-5-20250929-v1:0"}


def produced(agent: str) -> dict[str, str]:
    return {"agent": agent, **PRODUCED}


def plan() -> dict[str, Any]:
    return {
        "schema": "plan.v1",
        "alert_id": "ALT-000123",
        "typology": "structuring",
        "assessment": "needs_review",
        "confidence": 0.8,
        "rationale": "Three cash deposits just under $10,000 at different branches in one week.",
        "checks": {
            "diligence": [{"id": "income_source", "description": "Does the customer's income explain cash?"}],
            "transactions": [{"id": "cash_under_threshold", "description": "Cash deposits between $9,000 and $9,999"}],
            "screening": [{"id": "sanctions_pep", "description": "Screen the customer"}],
        },
        "produced_by": produced("triage"),
    }


def findings() -> dict[str, Any]:
    return {
        "schema": "findings.v1",
        "alert_id": "ALT-000123",
        "agent": "transactions",
        "round": 1,
        "status": "complete",
        "findings": [
            {
                "id": "F-TXN-1-01",
                "agent": "transactions",
                "check": "cash_under_threshold",
                "claim": "Cash deposit of $9,500.00 on 2026-11-02 at Parramatta branch",
                "source": {"system": "core_banking", "record_id": "TXN-00001234", "field": "amount", "value": 9500.0},
                "confidence": 1.0,
            }
        ],
        "leads": [
            {
                "kind": "account",
                "id": "ACC-000777",
                "reason": "Received the overseas wire",
                "from_finding": "F-TXN-1-01",
            }
        ],
        "open_questions": [],
        "checks_not_done": [],
        "produced_by": produced("transactions"),
    }


def sentence(text: str, ids: list[str], factual: bool = True) -> dict[str, Any]:
    return {"text": text, "factual": factual, "finding_ids": ids}


def draft(outcome: str = "lodge") -> dict[str, Any]:
    doc: dict[str, Any] = {
        "schema": "draft.v1",
        "alert_id": "ALT-000123",
        "attempt": 1,
        "recommendation": {
            "outcome": outcome,
            "reasons": [sentence("Deposits kept under the threshold.", ["F-TXN-1-01"])],
        },
        "produced_by": produced("drafter"),
    }
    if outcome == "close":
        doc["closure_rationale"] = [sentence("The deposits match the customer's car sale.", ["F-TXN-1-01"])]
    else:
        s = [sentence("The customer deposited $9,500.00 in cash on 2026-11-02.", ["F-TXN-1-01"])]
        doc["narrative"] = {"summary": s, "subjects": s, "grounds_for_suspicion": s, "transactions": s}
    return doc


def verdict(result: str = "pass") -> dict[str, Any]:
    return {
        "schema": "verdict.v1",
        "alert_id": "ALT-000123",
        "attempt": 1,
        "result": result,
        "checks": [{"check": "fact_match", "passed": result == "pass", "by": "code", "reason": "All amounts match"}],
        "produced_by": produced("checker"),
    }


def case_package() -> dict[str, Any]:
    return {
        "schema": "case-package.v1",
        "alert_id": "ALT-000123",
        "trace_id": "0af7651916cd43dd8448eb211c80319c",
        "status": "ready",
        "banners": [],
        "plan": plan(),
        "findings": [findings()],
        "draft": draft(),
        "verdict": verdict(),
        "versions": [produced(a) for a in ["triage", "transactions", "drafter", "checker"]],
        "draft_hash": "a" * 64,
        "usage": {"tokens": 120000, "seconds": 300.5, "tool_calls": 22},
        "created_at": "2026-11-05T03:15:00Z",
    }


def smr() -> dict[str, Any]:
    return {
        "schema": "smr.v1",
        "report_reference": "SMR-2026-000123",
        "reporting_entity": {"name": "Fictional Bank of Australia", "reference": "RE-000001"},
        "alert_id": "ALT-000123",
        "suspicion_formed_on": "2026-11-05",
        "grounds": ["money_laundering"],
        "typology": "structuring",
        "subjects": [
            {"customer_id": "CUS-000042", "name": "Alex Example", "role": "account_holder", "accounts": ["****4321"]}
        ],
        "grounds_for_suspicion": "The customer deposited $9,500.00 in cash on 2026-11-02.",
        "transactions": [
            {
                "transaction_id": "TXN-00001234",
                "date": "2026-11-02",
                "amount": 9500.0,
                "currency": "AUD",
                "type": "cash_deposit",
            }
        ],
        "prepared_by": "ANL-0001",
        "approved_at": "2026-11-05T05:00:00Z",
        "draft_hash": "a" * 64,
    }


def intake_event() -> dict[str, Any]:
    return {
        "source": "bank.case-system",
        "detail-type": "alert.assigned",
        "detail": {
            "alert_id": "ALT-000123",
            "alert_type": "structuring",
            "business_line": "retail",
            "assigned_analyst_id": "ANL-0001",
            "raised_at": "2026-11-05T01:00:00Z",
            "deadline_at": "2026-11-10T01:00:00Z",
            "terrorism_financing": False,
        },
    }


def label() -> dict[str, Any]:
    return {
        "schema": "label.v1",
        "alert_id": "ALT-000123",
        "outcome": "lodge",
        "typology": "structuring",
        "suspicious": True,
        "must_have_facts": [
            {
                "id": "deposit_1",
                "description": "First cash deposit",
                "system": "core_banking",
                "record_id": "TXN-00001234",
                "field": "amount",
            }
        ],
        "injection": {"planted": False},
    }


VALID = {
    "plan": plan,
    "findings": findings,
    "draft": draft,
    "verdict": verdict,
    "case-package": case_package,
    "smr": smr,
    "intake-event": intake_event,
    "label": label,
}


def mutate(doc: dict[str, Any], change: Any) -> dict[str, Any]:
    out = copy.deepcopy(doc)
    change(out)
    return out
