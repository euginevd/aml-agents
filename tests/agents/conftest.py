from collections.abc import Callable
from functools import cache
from typing import Any

import pytest
from aml_data.generator import build
from aml_stubs.app import Bank, make_bank
from aml_stubs.knowledge import LocalKnowledgeBase
from aml_stubs.store import Store
from aml_stubs.transport import InProcessTransport
from aml_tools.gateway import ToolGateway
from aml_tools.scope import Scope

AS_OF = "2026-11-30"


@cache
def raw_bank() -> dict[str, Any]:
    return build(2026)


def store() -> Store:
    b = dict(raw_bank())
    b.pop("labels")
    return Store.from_bank(b)


def scenario_alert(name: str) -> dict[str, Any]:
    return next(a for a in raw_bank()["alerts"] if a["scenario"] == name)


def alert_scope(alert: dict[str, Any], analyst: str = "ANL-0001") -> Scope:
    return Scope(
        alert["alert_id"],
        analyst,
        "6748a1c00123456789abcdef01234567",
        frozenset({alert["customer_id"]}),
        frozenset(alert["account_ids"]),
    )


@pytest.fixture
def bank() -> Bank:
    b = make_bank(store())
    return b


@pytest.fixture
def audit() -> list[dict[str, Any]]:
    return []


@pytest.fixture
def gateway(bank: Bank, audit: list[dict[str, Any]]) -> Callable[..., ToolGateway]:
    def make(caller: str, alert: dict[str, Any], analyst: str = "ANL-0001", **kw: Any) -> ToolGateway:
        transport = kw.pop("transport", None) or InProcessTransport(bank)
        return ToolGateway(
            caller,
            alert_scope(alert, analyst),
            transport,
            AS_OF,
            kb=LocalKnowledgeBase(),
            audit=audit.append,
            sleep=lambda s: None,
            **kw,
        )

    return make


@pytest.fixture
def assigned(bank: Bank) -> Callable[[str, str], dict[str, Any]]:
    """Assigns a scenario's alert to an analyst in the case system stub and returns the alert."""

    def go(scenario: str, analyst: str = "ANL-0001") -> dict[str, Any]:
        a = scenario_alert(scenario)
        from aml_stubs.http import Request

        assert (
            bank(Request("POST", f"/case-system/alerts/{a['alert_id']}/assign", body={"analyst_id": analyst})).status
            == 200
        )
        return a

    return go
