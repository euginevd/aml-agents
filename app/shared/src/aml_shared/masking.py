"""Masking applied by the tools before any record reaches a prompt (spec Data 6).

- Full card and account numbers: last four digits only.
- Tax file numbers, passport and licence numbers: removed; the agent sees only that one is held and verified.
- Full dates of birth: never returned to agents. Screening matches on them inside the tool.
- Health or other sensitive notes: removed.

The same functions mask model invocation logs and logs sent to the SIEM.
"""

import re
from typing import Any

ACCOUNT_RE = re.compile(r"\b\d{6,16}\b")
TFN_RE = re.compile(r"\b\d{3} ?\d{3} ?\d{3}\b")
DOC_RE = re.compile(r"\b[A-Z]\d{7}\b")


def last_four(number: str | None) -> str | None:
    return None if not number else "****" + number[-4:]


def mask_text(text: str) -> str:
    """Belt and braces for free text and logs: anything that looks like an identity or account number goes."""
    text = DOC_RE.sub("[document number removed]", text)
    text = TFN_RE.sub("[number removed]", text)
    return ACCOUNT_RE.sub(lambda m: "****" + m.group()[-4:], text)


def age_on(dob: str | None, as_of: str) -> int | None:
    if not dob:
        return None
    y, m, d = (int(x) for x in dob.split("-"))
    ay, am, ad = (int(x) for x in as_of.split("-"))
    return ay - y - ((am, ad) < (m, d))


def account(a: dict[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in a.items() if k not in {"account_number", "bsb"}}
    out["account_number"] = last_four(a.get("account_number"))
    return out


def transaction(t: dict[str, Any]) -> dict[str, Any]:
    out = dict(t)
    if cp := t.get("counterparty"):
        out["counterparty"] = {**cp, "account_number": last_four(cp.get("account_number"))}
    return out


def customer(c: dict[str, Any], as_of: str) -> dict[str, Any]:
    out = {k: v for k, v in c.items() if k not in {"identity", "date_of_birth", "notes", "restricted", "abn"}}
    ident = c.get("identity") or {}
    out["identity"] = {
        "document_type": ident.get("document_type"),
        "document_held": bool(ident.get("document_number")),
        "verified": bool(ident.get("verified")),
        "tax_file_number_held": bool(ident.get("tax_file_number")),
    }
    out["age"] = age_on(c.get("date_of_birth"), as_of)
    out["abn_held"] = bool(c.get("abn"))
    out["notes"] = [
        {k: n[k] for k in ("note_id", "written_on", "text") if k in n}
        for n in c.get("notes", [])
        if not n.get("sensitive")
    ]
    return out
