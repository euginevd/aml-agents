"""Loads the synthetic bank and indexes it for the stubs. Labels are never loaded here."""

import json
import os
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

from aml_data.generator import DEFAULT_SEED, build


@dataclass
class Store:
    meta: dict[str, Any]
    customers: dict[str, dict[str, Any]]
    accounts: dict[str, dict[str, Any]]
    transactions: dict[str, dict[str, Any]]
    by_account: dict[str, list[dict[str, Any]]]
    alerts: dict[str, dict[str, Any]]
    analysts: dict[str, dict[str, Any]]
    sanctions: list[dict[str, Any]]
    pep: list[dict[str, Any]]
    media: list[dict[str, Any]]
    links: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    @classmethod
    def from_bank(cls, bank: dict[str, Any]) -> "Store":
        by_account: dict[str, list[dict[str, Any]]] = {}
        for t in bank["transactions"]:
            by_account.setdefault(t["account_id"], []).append(t)
        for txns in by_account.values():
            txns.sort(key=lambda t: (t["date"], t["time"], t["transaction_id"]))
        s = cls(
            meta=bank["meta"],
            customers={c["customer_id"]: c for c in bank["customers"]},
            accounts={a["account_id"]: a for a in bank["accounts"]},
            transactions={t["transaction_id"]: t for t in bank["transactions"]},
            by_account=by_account,
            alerts={a["alert_id"]: a for a in bank["alerts"]},
            analysts={a["analyst_id"]: a for a in bank["analysts"]},
            sanctions=bank["screening"]["sanctions"],
            pep=bank["screening"]["pep"],
            media=bank["media"],
        )
        s.links = _links(bank)
        return s

    def can_see_customer(self, analyst_id: str | None, customer_id: str) -> bool:
        c = self.customers.get(customer_id)
        if c is None or not c["restricted"]:
            return True
        a = self.analysts.get(analyst_id or "")
        return bool(a and a["restricted_clearance"])

    def can_see_account(self, analyst_id: str | None, account_id: str) -> bool:
        a = self.accounts.get(account_id)
        return a is None or all(self.can_see_customer(analyst_id, h) for h in a["holder_ids"])


def _links(bank: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Directors, joint holders, and customers who share a phone, address or email. Worked out by code."""
    out: dict[str, list[dict[str, Any]]] = {c["customer_id"]: [] for c in bank["customers"]}
    for key, relation in [("phone", "shared_phone"), ("address", "shared_address"), ("email", "shared_email")]:
        groups: dict[str, list[str]] = {}
        for c in bank["customers"]:
            groups.setdefault(c[key], []).append(c["customer_id"])
        for value, ids in groups.items():
            if len(ids) < 2:
                continue
            for a in ids:
                out[a] += [
                    {"customer_id": b, "relation": relation, "detail": f"Same {key}: {value}"} for b in ids if b != a
                ]
    for acc in bank["accounts"]:
        if len(acc["holder_ids"]) > 1:
            for a in acc["holder_ids"]:
                out[a] += [
                    {"customer_id": b, "relation": "joint_holder", "detail": f"Joint holder of {acc['account_id']}"}
                    for b in acc["holder_ids"]
                    if b != a
                ]
    return out


def bank_path() -> Path:
    return Path(os.environ.get("AML_BANK_PATH", "data/out/bank.json"))


@cache
def default_store() -> Store:
    """data/out/bank.json if it exists, otherwise the default seed built in memory."""
    p = bank_path()
    bank = json.loads(p.read_text()) if p.exists() else build(DEFAULT_SEED)
    bank.pop("labels", None)
    return Store.from_bank(bank)
