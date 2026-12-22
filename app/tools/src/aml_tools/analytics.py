"""Transaction maths as plain code, so no model ever adds up money (spec Application 2 and 7).

Every number these return can be traced to the transaction IDs listed with it, which is what lets the Checker
match an amount in a draft back to the records.
"""

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from typing import Any

from aml_shared.untrusted import name_as_data

REPORTING_THRESHOLD = 10_000.00
NEAR_THRESHOLD = 9_000.00
PASS_THROUGH_HOURS = 48


def _when(t: dict[str, Any]) -> datetime:
    return datetime.fromisoformat(f"{t['date']}T{t.get('time') or '00:00'}")


def is_cash(t: dict[str, Any]) -> bool:
    return t.get("type") == "cash_deposit" or t.get("channel") == "cash"


def _money(x: float) -> float:
    return round(x + 0.0, 2)


def summary(txns: list[dict[str, Any]], *, expected_monthly_credits: float | None = None) -> dict[str, Any]:
    """Totals, cash near the reporting threshold, distinct senders, countries and pass-through for one account."""
    credits = [t for t in txns if t["direction"] == "credit"]
    debits = [t for t in txns if t["direction"] == "debit"]
    cash_near = [t for t in credits if is_cash(t) and NEAR_THRESHOLD <= t["amount"] < REPORTING_THRESHOLD]
    senders = {(t.get("counterparty") or {}).get("name") for t in credits} - {None}
    countries = Counter((t.get("counterparty") or {}).get("country") or "AU" for t in txns)
    months = {t["date"][:7] for t in txns} or {"none"}
    monthly_in = _money(sum(t["amount"] for t in credits) / len(months))
    out: dict[str, Any] = {
        "transaction_count": len(txns),
        "first_date": min((t["date"] for t in txns), default=None),
        "last_date": max((t["date"] for t in txns), default=None),
        "total_in": _money(sum(t["amount"] for t in credits)),
        "total_out": _money(sum(t["amount"] for t in debits)),
        "credit_count": len(credits),
        "debit_count": len(debits),
        "distinct_senders": len(senders),
        "average_monthly_in": monthly_in,
        "cash_near_threshold": {
            "count": len(cash_near),
            "total": _money(sum(t["amount"] for t in cash_near)),
            "transaction_ids": [t["transaction_id"] for t in cash_near],
            "branches": sorted({t["branch"] for t in cash_near if t.get("branch")}),
        },
        "countries": dict(sorted(countries.items())),
        "pass_through": pass_through(txns),
    }
    if expected_monthly_credits:
        out["times_expected_monthly_in"] = round(monthly_in / expected_monthly_credits, 2)
    return out


def pass_through(txns: list[dict[str, Any]], hours: int = PASS_THROUGH_HOURS) -> dict[str, Any]:
    """How much of what came in left again within `hours`. Each credit is matched to later debits, oldest first."""
    ordered = sorted(txns, key=_when)
    pool: list[list[Any]] = []  # [when, remaining, transaction_id]
    moved = 0.0
    pairs: list[dict[str, Any]] = []
    for t in ordered:
        when = _when(t)
        if t["direction"] == "credit":
            pool.append([when, t["amount"], t["transaction_id"]])
            continue
        need = t["amount"]
        for item in pool:
            if need <= 0:
                break
            if item[1] <= 0 or when - item[0] > timedelta(hours=hours) or when < item[0]:
                continue
            take = min(item[1], need)
            item[1] -= take
            need -= take
            moved += take
            pairs.append({"credit": item[2], "debit": t["transaction_id"], "amount": _money(take)})
    total_in = sum(t["amount"] for t in txns if t["direction"] == "credit")
    return {
        "hours": hours,
        "amount": _money(moved),
        "share_of_in": round(moved / total_in, 3) if total_in else 0.0,
        "pairs": pairs[:50],
    }


def structuring_days(txns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Days with two or more cash deposits that together pass the threshold while each stays under it."""
    by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in txns:
        if t["direction"] == "credit" and is_cash(t) and t["amount"] < REPORTING_THRESHOLD:
            by_day[t["date"]].append(t)
    out = []
    for day, ts in sorted(by_day.items()):
        total = sum(t["amount"] for t in ts)
        if len(ts) >= 2 and total >= REPORTING_THRESHOLD:
            out.append(
                {
                    "date": day,
                    "count": len(ts),
                    "total": _money(total),
                    "transaction_ids": [t["transaction_id"] for t in ts],
                }
            )
    return out


def flow_edges(account_id: str, txns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Money out of one account, grouped by where it went."""
    groups: dict[tuple[Any, ...], dict[str, Any]] = {}
    for t in txns:
        if t["direction"] != "debit":
            continue
        cp = t.get("counterparty") or {}
        key = (cp.get("account_id"), cp.get("name"), cp.get("country"))
        g = groups.setdefault(
            key,
            {
                "from_account": account_id,
                "to_account": cp.get("account_id"),
                "to_customer": cp.get("customer_id"),
                "to_name": name_as_data(cp.get("name")),
                "to_country": cp.get("country") or "AU",
                "to_institution": cp.get("institution"),
                "amount": 0.0,
                "count": 0,
                "transaction_ids": [],
            },
        )
        g["amount"] = _money(g["amount"] + t["amount"])
        g["count"] += 1
        g["transaction_ids"].append(t["transaction_id"])
    return sorted(groups.values(), key=lambda g: -g["amount"])


def days_between(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days
