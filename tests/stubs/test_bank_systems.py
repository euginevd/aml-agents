"""Core banking, customer and KYC, and screening stubs against their OpenAPI contracts."""

from aml_stubs.app import Bank
from aml_stubs.http import Request

from tests.stubs.conftest import conforms, raw_bank, scenario_alert, store

ANALYST = {"X-On-Behalf-Of": "ANL-0005"}
CLEARED = {"X-On-Behalf-Of": "ANL-0001"}


def get(bank: Bank, path: str, headers: dict[str, str] | None = None, **query: str):  # type: ignore[no-untyped-def]
    return bank(Request("GET", path, query, headers or ANALYST))


def test_account_and_transactions_match_the_contract(bank: Bank) -> None:
    alert = scenario_alert("structuring_tp")
    acc = alert["account_ids"][0]
    r = get(bank, f"/core-banking/accounts/{acc}")
    assert r.status == 200 and conforms("core-banking", "Account", r.body) == []
    r = get(bank, f"/core-banking/accounts/{acc}/transactions", **{"from": "2026-10-01"})
    assert r.status == 200 and r.body["transactions"]
    for t in r.body["transactions"]:
        assert conforms("core-banking", "Transaction", t) == []
        assert t["date"] >= "2026-10-01"
    tid = alert["transaction_ids"][0]
    r = get(bank, f"/core-banking/transactions/{tid}")
    assert r.status == 200 and r.body["type"] == "cash_deposit"


def test_unknown_records_are_404(bank: Bank) -> None:
    assert get(bank, "/core-banking/accounts/ACC-999999").status == 404
    assert get(bank, "/customer-kyc/customers/CUS-999999").status == 404


def test_restricted_customers_are_hidden_without_clearance(bank: Bank) -> None:
    staff = next(c for c in store().customers.values() if c["restricted"])
    assert get(bank, f"/customer-kyc/customers/{staff['customer_id']}").status == 403
    assert get(bank, f"/core-banking/accounts/{staff['account_ids'][0]}").status == 403
    assert get(bank, f"/customer-kyc/customers/{staff['customer_id']}", CLEARED).status == 200


def test_customer_summary_and_links_match_the_contract(bank: Bank) -> None:
    cid = scenario_alert("mule_tp")["customer_id"]
    r = get(bank, f"/customer-kyc/customers/{cid}")
    assert r.status == 200 and conforms("customer-kyc", "Customer", r.body) == []
    assert "restricted" not in r.body
    r = get(bank, f"/customer-kyc/customers/{cid}/summary")
    assert r.status == 200 and conforms("customer-kyc", "CustomerSummary", r.body) == []


def test_proof_case_ring_shares_contact_details(bank: Bank) -> None:
    alert = scenario_alert("mule_proof_case")
    txns = get(bank, f"/core-banking/accounts/{alert['account_ids'][0]}/transactions").body["transactions"]
    ring = {
        t["counterparty"]["customer_id"]
        for t in txns
        if t["direction"] == "debit" and t["counterparty"] and t["counterparty"]["customer_id"]
    }
    assert len(ring) == 3
    linked = set()
    for cid in ring:
        links = get(bank, f"/customer-kyc/customers/{cid}/links").body["links"]
        assert {x["relation"] for x in links} >= {"shared_phone", "shared_address"}
        linked |= {x["customer_id"] for x in links}
    fourth = linked - ring
    assert len(fourth) == 1


def test_screening_matches_listed_names_only(bank: Bank) -> None:
    pep = raw_bank()["screening"]["pep"][0]
    r = bank(
        Request("POST", "/screening/screen", {}, ANALYST, {"name": pep["name"], "date_of_birth": pep["date_of_birth"]})
    )
    assert r.status == 200 and r.body["matches"][0]["entry_id"] == pep["entry_id"]
    assert r.body["list_version"].startswith("screening-lists-")
    r = bank(Request("POST", "/screening/screen", {}, ANALYST, {"name": "Nobody Inparticular"}))
    assert r.body["matches"] == []


def test_adverse_media_search(bank: Bank) -> None:
    art = next(a for a in raw_bank()["media"] if "scam ring" in a["title"])
    r = get(bank, "/screening/media", name=art["names"][0])
    assert any(a["article_id"] == art["article_id"] for a in r.body["articles"])
    assert get(bank, "/screening/media", name="Nobody Inparticular").body["articles"] == []
