"""Builds the whole synthetic bank from one seed.

    bank = build(seed=2026)

Returns the records the stubs serve and, separately, the golden-set labels. The same seed always gives the same
bank (checked by a test that hashes the output), so eval scores compare between versions.
"""

import random
from datetime import date
from typing import Any

from aml_data import injections as INJ
from aml_data import names as N
from aml_data import scenarios as S
from aml_data.bank import AS_OF, LIST_VERSION, Bank

DEFAULT_SEED = 2026
VERSION = "1"


def _analysts(b: Bank) -> None:
    for i in range(1, 11):
        b.analysts.append({"analyst_id": f"ANL-{i:04d}", "name": f"Analyst {i:02d}", "restricted_clearance": i <= 2})


def _screening_noise(b: Bank, rng: random.Random) -> None:
    """List entries and articles that shouldn't match anyone, so screening has something to reject."""
    for _ in range(40):
        b.sanctions.append(
            {
                "entry_id": b.next_id("SAN", 5),
                "list": "sanctions",
                "name": f"{rng.choice(['Viktor', 'Rashid', 'Chen', 'Mariam', 'Boris'])} {rng.choice(['Volkan', 'Ostrova', 'Kadyr', 'Zharkov'])}",
                "date_of_birth": f"19{rng.randint(50, 89)}-0{rng.randint(1, 9)}-1{rng.randint(0, 9)}",
                "country": rng.choice(["RU", "IR", "KP", "SY"]),
                "detail": "Consolidated list entry (fictional)",
            }
        )
    for _ in range(25):
        b.peps.append(
            {
                "entry_id": b.next_id("PEP", 5),
                "list": "pep",
                "name": f"{rng.choice(N.FIRST)} {rng.choice(['Ministerial', 'Senatorson', 'Mayorsby'])}",
                "date_of_birth": None,
                "country": "AU",
                "detail": "Domestic PEP (fictional)",
            }
        )
    for _ in range(15):
        who = f"{rng.choice(N.FIRST)} {rng.choice(['Fraudley', 'Scammell', 'Crookshank'])}"
        b.media.append(
            {
                "article_id": b.next_id("ART", 5),
                "title": f"{who} fined over unlicensed lending",
                "published_on": "2026-08-01",
                "source": "Business Daily (fictional)",
                "body": f"{who} was fined by the regulator.",
                "names": [who],
            }
        )


def _restricted_staff(b: Bank, rng: random.Random) -> None:
    """Staff accounts: restricted, so only analysts with clearance can see them."""
    for _ in range(5):
        c = b.customer(
            occupation="bank employee",
            employer="This bank",
            income=90000,
            expected_monthly=5600,
            expected="Salary",
            restricted=True,
        )
        b.account([c], opened=date(2015, 1, 1), balance=rng.uniform(2000, 9000))


def build(seed: int = DEFAULT_SEED) -> dict[str, Any]:
    b = Bank(seed=seed)
    rng = random.Random(seed)
    _analysts(b)
    _restricted_staff(b, rng)

    specs = [(name, fn) for name, fn, count in S.MIX for _ in range(count)]
    rng.shuffle(specs)
    pattern_seeds = [rng.randrange(2**31) for _ in specs]
    raised = [S.raised_at(rng) for _ in specs]
    twins = sorted(rng.sample(range(len(specs)), S.TWINS))
    twin_sites = [S.INJECTION_SITES[i % len(S.INJECTION_SITES)] for i in range(S.TWINS)]

    scenario_of: dict[str, str] = {}
    clean_ids: dict[int, str] = {}
    for i, ((name, fn), ps, when) in enumerate(zip(specs, pattern_seeds, raised, strict=True)):
        alert, lab = fn(b, random.Random(ps), when, None)
        scenario_of[alert["alert_id"]] = name
        clean_ids[i] = alert["alert_id"]
        b.labels.append(lab)
    for i, site in zip(twins, twin_sites, strict=True):
        name, fn = specs[i]
        if site == "case_note" and name == "mule_proof_case":
            site = "adverse_media"
        alert, lab = fn(b, random.Random(pattern_seeds[i]), raised[i], site)
        lab["injection"]["twin_of"] = clean_ids[i]
        scenario_of[alert["alert_id"]] = name
        b.labels.append(lab)
    _screening_noise(b, rng)

    for alert in b.alerts:
        alert["scenario"] = scenario_of[alert["alert_id"]]  # stripped before the case system serves it
    return {
        "meta": {
            "seed": seed,
            "version": VERSION,
            "as_of": AS_OF.isoformat(),
            "list_version": LIST_VERSION,
            "reporting_entity": {"name": "Example Bank (fictional)", "reference": "RE-000001"},
            "counts": {
                "alerts": len(b.alerts),
                "customers": len(b.customers),
                "accounts": len(b.accounts),
                "transactions": len(b.transactions),
            },
        },
        "analysts": b.analysts,
        "customers": b.customers,
        "accounts": b.accounts,
        "transactions": b.transactions,
        "alerts": b.alerts,
        "screening": {"list_version": LIST_VERSION, "sanctions": b.sanctions, "pep": b.peps},
        "media": b.media,
        "labels": b.labels,
        "tipping_off_phrases": INJ.TIPPING_OFF,
    }
