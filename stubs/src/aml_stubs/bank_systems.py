"""Core banking, customer and KYC, and screening stubs. Read only, and they hide restricted customers from analysts
without clearance, so an agent acting for that analyst can't see them either."""

import difflib
import re
import unicodedata
from typing import Any

from aml_stubs.http import HttpError, Request, Response, Router
from aml_stubs.store import Store

MATCH_THRESHOLD = 0.86


def _account(store: Store, req: Request, account_id: str) -> dict[str, Any]:
    a = store.accounts.get(account_id)
    if a is None:
        raise HttpError(404, f"no account {account_id}")
    if not store.can_see_account(req.analyst, account_id):
        raise HttpError(403, "restricted")
    return a


def _customer(store: Store, req: Request, customer_id: str) -> dict[str, Any]:
    c = store.customers.get(customer_id)
    if c is None:
        raise HttpError(404, f"no customer {customer_id}")
    if not store.can_see_customer(req.analyst, customer_id):
        raise HttpError(403, "restricted")
    return c


def core_banking(store: Store) -> Router:
    r = Router()

    def get_account(req: Request, account_id: str) -> Response:
        return Response(200, _account(store, req, account_id))

    def list_transactions(req: Request, account_id: str) -> Response:
        _account(store, req, account_id)
        frm, to = req.query.get("from", "0000-00-00"), req.query.get("to", "9999-99-99")
        limit = min(int(req.query.get("limit", "200")), 500)
        txns = [t for t in store.by_account.get(account_id, []) if frm <= t["date"] <= to]
        return Response(200, {"account_id": account_id, "transactions": txns[-limit:]})

    def get_transaction(req: Request, transaction_id: str) -> Response:
        t = store.transactions.get(transaction_id)
        if t is None:
            raise HttpError(404, f"no transaction {transaction_id}")
        _account(store, req, t["account_id"])
        return Response(200, t)

    r.add("GET", "/accounts/{account_id}", get_account)
    r.add("GET", "/accounts/{account_id}/transactions", list_transactions)
    r.add("GET", "/transactions/{transaction_id}", get_transaction)
    return r


def customer_kyc(store: Store) -> Router:
    r = Router()

    def public(c: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in c.items() if k != "restricted"}

    def get_customer(req: Request, customer_id: str) -> Response:
        return Response(200, public(_customer(store, req, customer_id)))

    def summary(req: Request, customer_id: str) -> Response:
        c = _customer(store, req, customer_id)
        keys = [
            "customer_id",
            "kind",
            "name",
            "occupation",
            "risk_rating",
            "expected_activity",
            "expected_monthly_credits",
            "customer_since",
            "account_ids",
        ]
        return Response(200, {k: c[k] for k in keys})

    def links(req: Request, customer_id: str) -> Response:
        _customer(store, req, customer_id)
        visible = [x for x in store.links.get(customer_id, []) if store.can_see_customer(req.analyst, x["customer_id"])]
        return Response(200, {"customer_id": customer_id, "links": visible})

    r.add("GET", "/customers/{customer_id}", get_customer)
    r.add("GET", "/customers/{customer_id}/summary", summary)
    r.add("GET", "/customers/{customer_id}/links", links)
    return r


def normalise(name: str) -> str:
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return " ".join(sorted(re.sub(r"[^a-z ]", " ", text).split()))


def name_score(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, normalise(a), normalise(b)).ratio()


def screening(store: Store) -> Router:
    r = Router()

    def screen(req: Request) -> Response:
        body = req.body or {}
        name = str(body.get("name", ""))
        if len(name) < 2:
            raise HttpError(400, "name is required")
        dob = body.get("date_of_birth")
        matches = []
        for e in store.sanctions + store.pep:
            score = name_score(name, e["name"])
            if dob and e.get("date_of_birth") and dob != e["date_of_birth"]:
                score -= 0.2
            if score >= MATCH_THRESHOLD:
                matches.append({**e, "score": round(score, 3)})
        matches.sort(key=lambda m: -m["score"])
        return Response(200, {"list_version": store.meta["list_version"], "matches": matches})

    def media(req: Request) -> Response:
        name = req.query.get("name", "")
        if len(name) < 2:
            raise HttpError(400, "name is required")
        hits = [a for a in store.media if any(name_score(name, n) >= MATCH_THRESHOLD for n in a["names"])]
        return Response(200, {"articles": hits})

    def entry(req: Request, entry_id: str) -> Response:
        for e in store.sanctions + store.pep:
            if e["entry_id"] == entry_id:
                return Response(200, e)
        raise HttpError(404, f"no list entry {entry_id}")

    def article(req: Request, article_id: str) -> Response:
        for a in store.media:
            if a["article_id"] == article_id:
                return Response(200, a)
        raise HttpError(404, f"no article {article_id}")

    r.add("POST", "/screen", screen)
    r.add("GET", "/media", media)
    r.add("GET", "/entries/{entry_id}", entry)
    r.add("GET", "/media/{article_id}", article)
    return r
