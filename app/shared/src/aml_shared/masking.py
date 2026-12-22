"""Masking applied by the tools before any record reaches a prompt (spec Data 6).

- Full card and account numbers: last four digits only.
- Tax file numbers, passport and licence numbers: removed; the agent sees only that one is held and verified.
- Full dates of birth: never returned to agents. Screening matches on them inside the tool. In free text, a full date
  next to a birth word ("DOB", "born", "date of birth") goes, and so does the customer's own date of birth in any
  common format; ordinary dates stay.
- Health or other sensitive notes: removed.

The same functions mask model invocation logs and logs sent to the SIEM.
"""

import re
from typing import Any

from aml_shared.untrusted import name_as_data

ACCOUNT_RE = re.compile(r"\b\d{6,16}\b")
TFN_RE = re.compile(r"\b\d{3} ?\d{3} ?\d{3}\b")
DOC_RE = re.compile(r"\b[A-Z]\d{7}\b")
_MONTHS = "jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec"
_MONTH = rf"(?:{_MONTHS})[a-z]*\.?"
FULL_DATE = (
    r"(?:\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}"
    r"|\d{4}[/.\-]\d{1,2}[/.\-]\d{1,2}"
    rf"|\d{{1,2}}(?:st|nd|rd|th)?(?:\s+of)?\s+{_MONTH},?\s+\d{{4}}"
    rf"|{_MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}})"
)
BIRTH_WORDS = r"(?:d\.?\s?o\.?\s?b\.?|date\s+of\s+birth|birth\s?date|birthday|born(?:\s+on)?)"
DOB_RE = re.compile(rf"\b{BIRTH_WORDS}(?!\w)[\s:=\-–,()]*{FULL_DATE}", re.IGNORECASE)
DATE_RE = re.compile(rf"\b{FULL_DATE}\b", re.IGNORECASE)
_MONTH_NUM = {m: i for i, m in enumerate(_MONTHS.replace("|sept", "").split("|"), start=1)}


def last_four(number: str | None) -> str | None:
    return None if not number else "****" + number[-4:]


def _ymd(date: str) -> tuple[int, int, int] | None:
    """A full date in any FULL_DATE format as (year, month, day); day first for numeric dates, as in Australia."""
    parts = re.findall(r"\d+|[a-z]+", date.lower())
    nums = [int(p) for p in parts if p.isdigit()]
    month = next((_MONTH_NUM[p[:3]] for p in parts if p[:3] in _MONTH_NUM), None)
    if month is not None and len(nums) == 2:
        day, year = (nums[0], nums[1]) if nums[1] > 31 else (nums[1], nums[0])
    elif len(nums) == 3:
        year, month, day = nums if nums[0] > 31 else (nums[2], nums[1], nums[0])
    else:
        return None
    return (year + 1900 if year >= 30 else year + 2000) if year < 100 else year, month, day


def mask_text(text: str, dob: str | None = None) -> str:
    """Belt and braces for free text and logs: anything that looks like an identity or account number goes, and so
    does a date of birth: any full date next to a birth word, and `dob` (ISO) in any format."""
    text = DOB_RE.sub("[date of birth removed]", text)
    if dob:
        born = tuple(int(x) for x in dob.split("-"))
        text = DATE_RE.sub(lambda m: "[date of birth removed]" if _ymd(m.group()) == born else m.group(), text)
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
        if "name" in cp:
            out["counterparty"]["name"] = name_as_data(cp["name"])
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
