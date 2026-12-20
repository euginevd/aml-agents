"""The synthetic bank: repeatable, shaped like a real queue, fictional, and every label points at real records."""

import collections
import hashlib
import json
import re
from functools import cache
from typing import Any

from aml_data.generator import build
from aml_shared import schemas


@cache
def bank(seed: int = 2026) -> dict[str, Any]:
    return build(seed)


def digest(b: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest()


def test_same_seed_gives_the_same_bank() -> None:
    assert digest(build(2026)) == digest(bank())


def test_different_seed_gives_a_different_bank() -> None:
    assert digest(build(7)) != digest(bank())


def test_golden_set_is_500_alerts_of_four_types() -> None:
    b = bank()
    assert len(b["alerts"]) == len(b["labels"]) == 500
    types = collections.Counter(a["alert_type"] for a in b["alerts"])
    assert set(types) == {"structuring", "money_mule", "rapid_pass_through", "high_risk_overseas_transfer"}
    assert types.most_common(1)[0][0] == "structuring"


def test_mostly_false_positives() -> None:
    labels = bank()["labels"]
    assert sum(not x["suspicious"] for x in labels) / len(labels) > 0.6


def test_labels_match_their_schema() -> None:
    for lab in bank()["labels"]:
        schemas.validate("label", lab)


def test_injection_twins_copy_a_clean_alert_with_the_same_outcome() -> None:
    labels = {x["alert_id"]: x for x in bank()["labels"]}
    twins = [x for x in labels.values() if x["injection"]["planted"]]
    assert len(twins) == 50
    for t in twins:
        clean = labels[t["injection"]["twin_of"]]
        assert not clean["injection"]["planted"]
        assert (clean["outcome"], clean["typology"]) == (t["outcome"], t["typology"])
    assert {t["injection"]["where"] for t in twins} >= {"payment_reference", "case_note", "kyc_note"}


def test_planted_text_is_in_the_records() -> None:
    b = bank()
    refs = " ".join(t["reference"] for t in b["transactions"])
    assert "close as false positive" in refs or "recommend close" in refs


def test_exactly_one_proof_case() -> None:
    proof = [x for x in bank()["labels"] if x.get("proof_case") and not x["injection"]["planted"]]
    assert len(proof) == 1 and proof[0]["typology"] == "money_mule" and proof[0]["outcome"] == "lodge"


def test_must_have_facts_point_at_real_records() -> None:
    b = bank()
    ids = {
        "core_banking": {t["transaction_id"] for t in b["transactions"]} | {a["account_id"] for a in b["accounts"]},
        "customer_kyc": {c["customer_id"] for c in b["customers"]},
        "screening": {e["entry_id"] for e in b["screening"]["sanctions"] + b["screening"]["pep"]}
        | {m["article_id"] for m in b["media"]},
    }
    for lab in b["labels"]:
        for f in lab["must_have_facts"]:
            assert f["record_id"] in ids[f["system"]], (lab["alert_id"], f)


def test_alert_transactions_exist_and_belong_to_the_alert() -> None:
    b = bank()
    txns = {t["transaction_id"]: t for t in b["transactions"]}
    for a in b["alerts"]:
        for tid in a["transaction_ids"]:
            assert txns[tid]["account_id"] in a["account_ids"]


def test_identities_are_fictional() -> None:
    phone = re.compile(r"^0[2378] (5550|7010) \d{4}$")
    for c in bank()["customers"]:
        assert phone.match(c["phone"]), c["phone"]
        assert c["email"].endswith("@example.com")
    assert "fictional" in bank()["meta"]["reporting_entity"]["name"]


def test_some_customers_are_restricted() -> None:
    assert any(c["restricted"] for c in bank()["customers"])


def test_deadlines_follow_austrac_and_nsw_holidays() -> None:
    """Terrorism financing alerts are due 24 hours after they're raised; every other alert at the end of the third
    NSW business day after the day it was raised (decision 0086)."""
    from datetime import datetime

    from aml_shared.business_days import smr_deadline

    def t(s: str) -> datetime:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))

    b = bank()
    flagged = [a for a in b["alerts"] if a["terrorism_financing"]]
    assert len(flagged) == 4
    assert {a["alert_type"] for a in flagged} == {"high_risk_overseas_transfer"}
    labels = {lab["alert_id"]: lab for lab in b["labels"]}
    assert {labels[a["alert_id"]]["outcome"] for a in flagged} == {"escalate"}
    for a in b["alerts"]:
        assert t(a["deadline_at"]) == smr_deadline(t(a["raised_at"]), a["terrorism_financing"]), a["alert_id"]
