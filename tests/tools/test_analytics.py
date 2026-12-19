from aml_tools import analytics


def txn(i: int, d: str, amount: float, direction: str, **kw: object) -> dict[str, object]:
    return {"transaction_id": f"T{i}", "date": d, "time": "10:00", "amount": amount, "direction": direction} | kw


def test_pass_through_within_48_hours() -> None:
    ts = [
        txn(1, "2026-11-01", 1000, "credit"),
        txn(2, "2026-11-02", 900, "debit"),
        txn(3, "2026-11-10", 500, "credit"),
        txn(4, "2026-11-20", 500, "debit"),
    ]
    p = analytics.pass_through(ts)
    assert p["amount"] == 900 and p["share_of_in"] == 0.6
    assert p["pairs"] == [{"credit": "T1", "debit": "T2", "amount": 900}]


def test_structuring_days_and_near_threshold() -> None:
    ts = [
        txn(1, "2026-11-01", 9500, "credit", type="cash_deposit", branch="A"),
        txn(2, "2026-11-01", 9200, "credit", type="cash_deposit", branch="B"),
        txn(3, "2026-11-02", 12000, "credit", type="cash_deposit", branch="A"),
        txn(4, "2026-11-03", 9100, "credit", type="transfer"),
    ]
    s = analytics.summary(ts, expected_monthly_credits=10000)
    assert s["cash_near_threshold"] == {
        "count": 2,
        "total": 18700,
        "transaction_ids": ["T1", "T2"],
        "branches": ["A", "B"],
    }
    assert analytics.structuring_days(ts) == [
        {"date": "2026-11-01", "count": 2, "total": 18700, "transaction_ids": ["T1", "T2"]}
    ]
    assert s["times_expected_monthly_in"] == 3.98


def test_flow_edges_group_by_destination() -> None:
    cp = {"account_id": "ACC-000002", "customer_id": "CUS-000002", "name": "B", "country": "AU"}
    ts = [
        txn(1, "2026-11-01", 100, "debit", counterparty=cp),
        txn(2, "2026-11-02", 50.5, "debit", counterparty=cp),
        txn(3, "2026-11-02", 70, "credit", counterparty=cp),
    ]
    [e] = analytics.flow_edges("ACC-000001", ts)
    assert e["amount"] == 150.5 and e["count"] == 2 and e["to_customer"] == "CUS-000002"


def test_empty() -> None:
    s = analytics.summary([])
    assert s["transaction_count"] == 0 and s["pass_through"]["share_of_in"] == 0.0
