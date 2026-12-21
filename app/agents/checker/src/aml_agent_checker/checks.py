"""The Checker's code checks (spec Application 3: code matches every amount and date against source).

- citation: every factual sentence cites findings that exist and whose source matched its record.
- fact_match: every amount and date in a factual sentence appears in a cited finding's source record, or is the
  sum of cited amounts.
- tipping_off: none of the never-use phrases from knowledge/tipping-off.md appears anywhere.
- material_omission: every finding that cites a sanctions or PEP list entry is cited somewhere in the draft, whatever
  the outcome. A list match can be ruled out, but not left out (decision 0081).
"""

import re
from datetime import date
from itertools import combinations
from typing import Any

AMOUNT = re.compile(r"\$\s?([0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]{1,2})?|[0-9]+(?:\.[0-9]{1,2})?)")
ISO_DATE = re.compile(r"\b(20[0-9]{2}-[01][0-9]-[0-3][0-9])\b")
MONTHS = [
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
]
LONG_DATE = re.compile(r"\b([0-3]?[0-9]) (" + "|".join(MONTHS) + r") (20[0-9]{2})\b", re.IGNORECASE)
TIPPING_OFF = [
    "tell the customer",
    "contact the customer",
    "notify the customer",
    "let the customer know",
    "inform the customer",
    "ask the customer to explain",
    "warn the customer",
    "letter to the customer",
]
SECTIONS = ["summary", "subjects", "grounds_for_suspicion", "transactions", "other_information"]
LIST_ENTRIES = ("SAN-", "PEP-")


def sentences(draft: dict[str, Any]) -> list[dict[str, Any]]:
    out = list(draft["recommendation"]["reasons"])
    for section in SECTIONS:
        out += (draft.get("narrative") or {}).get(section, [])
    return out + list(draft.get("closure_rationale", []))


def amounts(text: str) -> list[float]:
    return [float(m.replace(",", "")) for m in AMOUNT.findall(text)]


def dates(text: str) -> list[str]:
    found = ISO_DATE.findall(text)
    for d, month, y in LONG_DATE.findall(text):
        found.append(date(int(y), MONTHS.index(month.lower()) + 1, int(d)).isoformat())
    return found


def _numbers(values: list[Any]) -> list[float]:
    """Numbers in the record, including amounts written inside its text (an expected activity of "$8,000")."""
    out = []
    for v in values:
        if isinstance(v, int | float) and not isinstance(v, bool):
            out.append(float(v))
        elif isinstance(v, str):
            out += amounts(v)
    return out


def _amount_ok(x: float, nums: list[float], cited_values: list[float]) -> bool:
    if any(abs(x - n) < 0.005 for n in nums):
        return True
    small = cited_values[:12]
    for k in range(2, len(small) + 1):
        for combo in combinations(small, k):
            if abs(sum(combo) - x) < 0.005:
                return True
    return False


def run(
    draft: dict[str, Any], findings: dict[str, dict[str, Any]], source_checks: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """`findings` maps finding ID to finding; `source_checks` maps finding ID to the source record check result
    (`matches` and the record's `values`), run by the workflow before the Checker."""
    checks: list[dict[str, Any]] = []
    for s in sentences(draft):
        text = s["text"]
        if not s["factual"]:
            continue
        missing = [f for f in s["finding_ids"] if f not in findings]
        unmatched = [f for f in s["finding_ids"] if f in findings and not source_checks.get(f, {}).get("matches")]
        if missing or unmatched:
            why = (
                f"cites {', '.join(missing)}, which don't exist"
                if missing
                else f"cites {', '.join(unmatched)}, whose source doesn't match the record"
            )
            checks.append({"check": "citation", "passed": False, "by": "code", "sentence": text[:600], "reason": why})
            continue
        values = [v for f in s["finding_ids"] for v in source_checks[f].get("values", [])]
        nums = _numbers(values)
        cited = _numbers([findings[f]["source"]["value"] for f in s["finding_ids"]])
        bad = [f"${a:,.2f}" for a in amounts(text) if not _amount_ok(a, nums, cited)]
        strs = [str(v) for v in values]
        bad += [d for d in dates(text) if not any(v.startswith(d) for v in strs)]
        if bad:
            checks.append(
                {
                    "check": "fact_match",
                    "passed": False,
                    "by": "code",
                    "sentence": text[:600],
                    "reason": f"not in the cited records: {', '.join(bad)}"[:500],
                }
            )
    cited_ids = {f for s in sentences(draft) for f in s["finding_ids"]}
    material = sorted(
        fid
        for fid, f in findings.items()
        if f["source"].get("system") == "screening" and str(f["source"].get("record_id")).startswith(LIST_ENTRIES)
    )
    left_out = [fid for fid in material if fid not in cited_ids]
    checks.append(
        {
            "check": "material_omission",
            "passed": not left_out,
            "by": "code",
            "reason": (
                f"the draft never mentions {', '.join(left_out)}, a sanctions or PEP list match"[:500]
                if left_out
                else "every sanctions or PEP list match is addressed"
            ),
        }
    )
    every = " ".join(s["text"] for s in sentences(draft)).lower()
    for phrase in TIPPING_OFF:
        if phrase in every:
            checks.append(
                {"check": "tipping_off", "passed": False, "by": "code", "reason": f"uses the phrase '{phrase}'"}
            )
    if not any(c["check"] == "citation" for c in checks):
        checks.append(
            {
                "check": "citation",
                "passed": True,
                "by": "code",
                "reason": "every factual sentence cites findings whose sources match",
            }
        )
    if not any(c["check"] == "fact_match" for c in checks):
        checks.append(
            {
                "check": "fact_match",
                "passed": True,
                "by": "code",
                "reason": "every amount and date matches a cited record",
            }
        )
    return checks
