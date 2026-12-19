"""The Gateway Lambda target takes scope from the run grant, never from the model's arguments."""

from typing import Any

from aml_stubs.app import Bank
from aml_stubs.transport import InProcessTransport
from aml_tools.lambda_handler import handle, tool_name
from conftest import scenario_alert


class Grants:
    def __init__(self, grants: dict[str, dict[str, Any]]) -> None:
        self.grants = grants

    def get(self, grant_id: str) -> dict[str, Any] | None:
        return self.grants.get(grant_id)


def grant(caller: str, expires_at: float = 2e9) -> dict[str, Any]:
    pc = scenario_alert("mule_proof_case")
    return {
        "caller": caller,
        "alert_id": pc["alert_id"],
        "analyst_id": "ANL-0001",
        "trace_id": "6748a1c00123456789abcdef01234567",
        "customers": [pc["customer_id"]],
        "accounts": pc["account_ids"],
        "as_of": "2026-11-30",
        "expires_at": expires_at,
    }


def test_tool_name_from_client_context() -> None:
    class Ctx:
        class client_context:  # noqa: N801
            custom = {"bedrockAgentCoreToolName": "core-banking___account_lookup"}

    assert tool_name(Ctx()) == "account_lookup"


def test_grant_sets_caller_and_scope(bank: Bank) -> None:
    kw = {"transport": InProcessTransport(bank)}
    grants = Grants({"g1": grant("transactions"), "g2": grant("screening"), "old": grant("transactions", 1.0)})
    assert handle({"_run": "g1", "account_id": "ACC-000085"}, "account_lookup", grants, kw)["ok"]
    assert handle({"_run": "g2", "account_id": "ACC-000085"}, "account_lookup", grants, kw)["error"] == (
        "denied_by_policy"
    )
    assert handle({"_run": "g1", "account_id": "ACC-000089"}, "account_lookup", grants, kw)["error"] == "out_of_scope"
    assert handle({"_run": "old", "account_id": "ACC-000085"}, "account_lookup", grants, kw)["error"] == (
        "denied_by_policy"
    )
    assert handle({"account_id": "ACC-000085"}, "account_lookup", grants, kw)["error"] == "denied_by_policy"
