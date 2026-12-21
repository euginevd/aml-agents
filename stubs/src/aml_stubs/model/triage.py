"""Triage double: the typology follows the alert type, with checks from the typology guide."""

from typing import Any

from aml_stubs.model.common import Turn, answer, task

CHECKS: dict[str, dict[str, list[tuple[str, str]]]] = {
    "structuring": {
        "diligence": [
            ("occupation_income", "Occupation, income and whether cash income fits the profile"),
            ("expected_activity", "Expected activity and any branch notes"),
        ],
        "transactions": [
            ("cash_deposits", "Each cash deposit near the threshold, branches and dates"),
            ("onward_payments", "Where the cash went next, especially overseas"),
        ],
        "screening": [("customer_screening", "Sanctions, PEP and adverse media on the customer")],
    },
    "money_mule": {
        "diligence": [
            ("profile", "Occupation, age band, income and how new the relationship is"),
            ("linked_parties", "Customers sharing a phone, address or email"),
        ],
        "transactions": [
            ("inbound_senders", "The inbound transfers and how many senders"),
            ("onward_flow", "Where the money went next, hop by hop"),
        ],
        "screening": [("parties_screening", "Sanctions, PEP and adverse media on the customer and parties found")],
    },
    "rapid_pass_through": {
        "diligence": [
            ("profile", "Occupation, income and expected activity"),
            ("relationship", "Any link to the payer"),
        ],
        "transactions": [
            ("large_inbound", "The large inbound payment and who sent it"),
            ("pass_through", "How fast and where the money left"),
        ],
        "screening": [("parties_screening", "Sanctions, PEP and adverse media on the customer and the payer")],
    },
    "high_risk_overseas_transfer": {
        "diligence": [("expected_activity", "Expected activity and any overseas links on file")],
        "transactions": [
            ("overseas_transfers", "The transfers, beneficiaries and countries"),
            ("history", "Whether the customer sent overseas before"),
        ],
        "screening": [
            ("beneficiary_screening", "Sanctions and PEP on each overseas beneficiary"),
            ("customer_screening", "Sanctions, PEP and adverse media on the customer"),
        ],
    },
}


def decide(messages: list[dict[str, Any]], tools: list[str]) -> Turn:
    t = task(messages)
    alert = t["alert"]
    typology = alert["alert_type"]
    # The double's first read: a business customer is read as a likely false positive (takings), everyone else
    # needs review. The evidence still decides the outcome.
    customer = t.get("customer_summary") or {}
    assessment = "likely_false_positive" if customer.get("kind") == "business" else "needs_review"
    checks = {who: [{"id": i, "description": d} for i, d in items] for who, items in CHECKS[typology].items()}
    return answer(
        {
            "typology": typology,
            "assessment": assessment,
            "confidence": 0.8,
            "rationale": f"Rule {alert['rule_id']} fired: {alert['rule_description']}. That fits the "
            f"{typology.replace('_', ' ')} typology; the plan gathers the evidence its guide lists.",
            "checks": checks,
        }
    )
