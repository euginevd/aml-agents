"""The bank's records and the helpers that build them. Scenarios in scenarios.py plant the typologies."""

import random
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Any

from aml_shared.business_days import smr_deadline

from aml_data import names as N

AS_OF = date(2026, 11, 30)
HISTORY_FROM = date(2026, 6, 1)
LIST_VERSION = "screening-lists-2026.11.3"


def money(x: float) -> float:
    return round(x + 0.0, 2)


def smr_due(raised_at: str, terrorism_financing: bool) -> str:
    """The case system's SMR deadline for an alert raised at `raised_at` (UTC, ending in Z): AUSTRAC's 24 hours or
    3 business days, with NSW public and bank holidays left out."""
    raised = datetime.fromisoformat(raised_at.replace("Z", "+00:00"))
    return smr_deadline(raised, terrorism_financing).replace(tzinfo=None).isoformat() + "Z"


@dataclass
class Bank:
    """Mutable builder. `ids` hands out sequential IDs so the same seed gives the same IDs."""

    seed: int
    customers: list[dict[str, Any]] = field(default_factory=list)
    accounts: list[dict[str, Any]] = field(default_factory=list)
    transactions: list[dict[str, Any]] = field(default_factory=list)
    alerts: list[dict[str, Any]] = field(default_factory=list)
    labels: list[dict[str, Any]] = field(default_factory=list)
    sanctions: list[dict[str, Any]] = field(default_factory=list)
    peps: list[dict[str, Any]] = field(default_factory=list)
    media: list[dict[str, Any]] = field(default_factory=list)
    analysts: list[dict[str, Any]] = field(default_factory=list)
    counters: dict[str, int] = field(default_factory=dict)
    phones_used: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.id_rng = random.Random(self.seed * 7919 + 1)  # identities, separate from scenario patterns
        self._acc_index: dict[str, dict[str, Any]] = {}
        self._cus_index: dict[str, dict[str, Any]] = {}

    def next_id(self, prefix: str, width: int) -> str:
        self.counters[prefix] = self.counters.get(prefix, 0) + 1
        return f"{prefix}-{self.counters[prefix]:0{width}d}"

    # identities -------------------------------------------------------------------------------------------
    def person_name(self) -> str:
        return f"{self.id_rng.choice(N.FIRST)} {self.id_rng.choice(N.LAST)}"

    def address(self) -> tuple[str, str]:
        suburb, state, postcode, area = self.id_rng.choice(N.SUBURBS)
        return f"{self.id_rng.randint(1, 240)} {self.id_rng.choice(N.STREETS)}, {suburb} {state} {postcode}", area

    def phone(self, area: str) -> str:
        while True:
            block = self.id_rng.choice(["5550", "7010"])
            p = f"{area} {block} {self.id_rng.randint(0, 9999):04d}"
            if p not in self.phones_used:
                self.phones_used.add(p)
                return p

    def dob(self, min_age: int, max_age: int) -> str:
        age = self.id_rng.randint(min_age, max_age)
        return date(AS_OF.year - age, self.id_rng.randint(1, 12), self.id_rng.randint(1, 28)).isoformat()

    # records ----------------------------------------------------------------------------------------------
    def customer(
        self,
        *,
        kind: str = "individual",
        name: str | None = None,
        occupation: str,
        employer: str | None = None,
        income: float | None = None,
        risk: str = "low",
        expected_monthly: float,
        expected: str,
        since: date | None = None,
        min_age: int = 25,
        max_age: int = 60,
        notes: list[dict[str, Any]] | None = None,
        address: str | None = None,
        phone: str | None = None,
        restricted: bool = False,
        country: str = "AU",
    ) -> dict[str, Any]:
        cid = self.next_id("CUS", 6)
        addr, area = self.address()
        c: dict[str, Any] = {
            "customer_id": cid,
            "kind": kind,
            "name": name or self.person_name(),
            "date_of_birth": self.dob(min_age, max_age) if kind == "individual" else None,
            "abn": f"{self.id_rng.randint(10, 99)} {self.id_rng.randint(100, 999)} {self.id_rng.randint(100, 999)} {self.id_rng.randint(100, 999)}"
            if kind == "business"
            else None,
            "address": address or addr,
            "phone": phone or self.phone(area),
            "email": f"{cid.lower()}@example.com",
            "country_of_residence": country,
            "occupation": occupation,
            "employer": employer,
            "annual_income": income,
            "risk_rating": risk,
            "expected_monthly_credits": money(expected_monthly),
            "expected_activity": expected,
            "customer_since": (
                since or date(self.id_rng.randint(2012, 2024), self.id_rng.randint(1, 12), 1)
            ).isoformat(),
            "account_ids": [],
            "identity": {
                "document_type": self.id_rng.choice(["passport", "drivers_licence"]),
                "document_number": f"X{self.id_rng.randint(1000000, 9999999)}",
                "verified": True,
                "tax_file_number": f"{self.id_rng.randint(100, 999)} {self.id_rng.randint(100, 999)} {self.id_rng.randint(100, 999)}",
            },
            "notes": notes or [],
            "restricted": restricted,
        }
        for i, n in enumerate(c["notes"], 1):
            n.setdefault("note_id", f"{cid}-N{i}")
        self.customers.append(c)
        self._cus_index[cid] = c
        return c

    def account(
        self,
        holders: list[dict[str, Any]],
        *,
        kind: str = "transaction",
        opened: date | None = None,
        balance: float = 0.0,
    ) -> dict[str, Any]:
        aid = self.next_id("ACC", 6)
        a = {
            "account_id": aid,
            "account_number": f"{self.id_rng.randint(100000000, 999999999)}",
            "bsb": f"000-{self.id_rng.randint(100, 999)}",
            "type": kind,
            "holder_ids": [h["customer_id"] for h in holders],
            "opened_on": (opened or date(2020, 1, 1)).isoformat(),
            "status": "open",
            "balance": money(balance),
            "currency": "AUD",
            "branch": self.id_rng.choice(N.BRANCHES),
        }
        for h in holders:
            h["account_ids"].append(aid)
        self.accounts.append(a)
        self._acc_index[aid] = a
        return a

    def get_account(self, aid: str) -> dict[str, Any]:
        return self._acc_index[aid]

    def get_customer(self, cid: str) -> dict[str, Any]:
        return self._cus_index[cid]

    def txn(
        self,
        account: dict[str, Any],
        when: date,
        amount: float,
        direction: str,
        ttype: str,
        channel: str,
        *,
        reference: str = "",
        counterparty: dict[str, Any] | None = None,
        branch: str | None = None,
        at: time | None = None,
        rng: random.Random | None = None,
    ) -> dict[str, Any]:
        r = rng or self.id_rng
        amount = money(amount)
        account["balance"] = money(account["balance"] + (amount if direction == "credit" else -amount))
        t = {
            "transaction_id": self.next_id("TXN", 8),
            "account_id": account["account_id"],
            "date": when.isoformat(),
            "time": (at or time(r.randint(8, 19), r.randint(0, 59))).strftime("%H:%M"),
            "amount": amount,
            "currency": "AUD",
            "direction": direction,
            "type": ttype,
            "channel": channel,
            "branch": branch,
            "counterparty": counterparty,
            "reference": reference[:140],
            "balance_after": account["balance"],
        }
        self.transactions.append(t)
        return t

    def internal_cp(self, account: dict[str, Any]) -> dict[str, Any]:
        holder = self.get_customer(account["holder_ids"][0])
        return {
            "name": holder["name"],
            "account_id": account["account_id"],
            "customer_id": holder["customer_id"],
            "account_number": None,
            "institution": "This bank",
            "country": "AU",
        }

    def external_cp(self, name: str, *, country: str = "AU", institution: str | None = None) -> dict[str, Any]:
        return {
            "name": name,
            "account_id": None,
            "customer_id": None,
            "account_number": f"{self.id_rng.randint(100000000, 999999999)}",
            "institution": institution or self.id_rng.choice(N.INSTITUTIONS),
            "country": country,
        }

    def alert(
        self,
        *,
        alert_type: str,
        rule_id: str,
        rule: str,
        customer: dict[str, Any],
        accounts: list[dict[str, Any]],
        txns: list[dict[str, Any]],
        raised: datetime,
        notes: list[str] | None = None,
    ) -> dict[str, Any]:
        aid = self.next_id("ALT", 6)
        a = {
            "alert_id": aid,
            "alert_type": alert_type,
            # The customer's business line (decision 0095): retail for individuals, business banking for businesses.
            "business_line": "retail" if customer["kind"] == "individual" else "business",
            "rule_id": rule_id,
            "rule_description": rule,
            "status": "new",
            "customer_id": customer["customer_id"],
            "account_ids": [x["account_id"] for x in accounts],
            "transaction_ids": [t["transaction_id"] for t in txns],
            "assigned_analyst_id": None,
            "raised_at": raised.isoformat() + "Z",
            "deadline_at": smr_due(raised.isoformat() + "Z", terrorism_financing=False),
            "terrorism_financing": False,
            "notes": [
                {
                    "note_id": f"{aid}-N{i}",
                    "author": "transaction-monitoring",
                    "text": text,
                    "created_at": raised.isoformat() + "Z",
                }
                for i, text in enumerate(notes or [], 1)
            ],
        }
        self.alerts.append(a)
        return a

    # normal behaviour ---------------------------------------------------------------------------------------
    def salaried_history(self, rng: random.Random, c: dict[str, Any], acct: dict[str, Any], *, until: date) -> None:
        """Fortnightly pay, rent or mortgage, bills and card spending from HISTORY_FROM to `until`."""
        pay = money((c["annual_income"] or 60000) / 26 * 0.74)
        employer = self.external_cp(c["employer"] or "Employer Pty Ltd")
        d = HISTORY_FROM + timedelta(days=rng.randint(0, 13))
        while d <= until:
            self.txn(
                acct,
                d,
                pay,
                "credit",
                "salary",
                "payroll",
                reference=f"SALARY {c['employer'] or ''}".strip(),
                counterparty=employer,
                rng=rng,
            )
            self.txn(
                acct,
                d + timedelta(days=1),
                money(pay * rng.uniform(0.35, 0.5)),
                "debit",
                "bill",
                "online",
                reference="Rent",
                counterparty=self.external_cp("Harbour Realty (fictional)"),
                rng=rng,
            )
            for _ in range(rng.randint(4, 7)):
                self.txn(
                    acct,
                    d + timedelta(days=rng.randint(1, 13)),
                    money(rng.uniform(8, 180)),
                    "debit",
                    "card",
                    "card",
                    reference=rng.choice(["Groceries", "Fuel", "Pharmacy", "Cafe", "Online store"]),
                    rng=rng,
                )
            if rng.random() < 0.5:
                self.txn(
                    acct,
                    d + timedelta(days=rng.randint(2, 12)),
                    money(rng.uniform(60, 260)),
                    "debit",
                    "bill",
                    "online",
                    reference=rng.choice(["Electricity", "Phone", "Internet", "Insurance"]),
                    counterparty=self.external_cp("Utility Co (fictional)"),
                    rng=rng,
                )
            d += timedelta(days=14)

    def business_history(
        self,
        rng: random.Random,
        c: dict[str, Any],
        acct: dict[str, Any],
        *,
        until: date,
        cash_low: float,
        cash_high: float,
        per_week: int,
    ) -> list[dict[str, Any]]:
        """A cash business banking its takings: regular cash deposits and supplier payments."""
        out = []
        d = HISTORY_FROM
        while d <= until:
            for k in range(per_week):
                day = d + timedelta(days=k * (7 // max(per_week, 1)))
                out.append(
                    self.txn(
                        acct,
                        day,
                        money(rng.uniform(cash_low, cash_high)),
                        "credit",
                        "cash_deposit",
                        "branch",
                        branch=rng.choice(N.BRANCHES[:3]),
                        reference="Takings",
                        rng=rng,
                    )
                )
            self.txn(
                acct,
                d + timedelta(days=3),
                money(rng.uniform(2000, 6000)),
                "debit",
                "transfer_out",
                "online",
                reference="Supplier invoice",
                counterparty=self.external_cp("Wholesale Foods (fictional)"),
                rng=rng,
            )
            d += timedelta(days=7)
        return out
