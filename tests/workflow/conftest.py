from functools import cache
from typing import Any

from aml_data.generator import build
from aml_stubs.store import Store


@cache
def raw_bank() -> dict[str, Any]:
    return build(2026)


def store() -> Store:
    b = dict(raw_bank())
    b.pop("labels")
    return Store.from_bank(b)


def scenario_alert(name: str) -> dict[str, Any]:
    return next(a for a in raw_bank()["alerts"] if a["scenario"] == name)


def label(alert_id: str) -> dict[str, Any]:
    return next(lab for lab in raw_bank()["labels"] if lab["alert_id"] == alert_id)
