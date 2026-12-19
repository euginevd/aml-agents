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


def test_the_gateway_path_never_acts_as_the_workflow(bank: Bank) -> None:
    """A grant naming the workflow, or anything but an agent, opens nothing through the Gateway target, so a direct
    call can't reach save_package, hold_task_token or close_alert (decision 0081)."""
    kw = {"transport": InProcessTransport(bank)}
    pc = scenario_alert("mule_proof_case")
    grants = Grants({"wf": grant("aml-workflow"), "x": grant("someone")})
    for g in ("wf", "x"):
        out = handle({"_run": g, "alert_id": pc["alert_id"]}, "close_alert", grants, kw)
        assert out == {"ok": False, "error": "denied_by_policy", "detail": "the grant isn't an agent's"}
        assert handle({"_run": g, "alert_id": pc["alert_id"]}, "read_alert", grants, kw)["ok"] is False


def test_a_run_claim_in_the_grant_table_is_not_a_grant() -> None:
    from aml_tools.lambda_handler import DynamoGrantStore

    class Table:
        def get_item(self, **kw: Any) -> dict[str, Any]:
            key = kw["Key"]["grant_id"]["S"]
            if key.startswith("run#"):
                return {"Item": {"grant_id": {"S": key}, "owner": {"S": "exec-1"}}}
            return {}

    store = DynamoGrantStore("grants", Table())
    assert store.get("run#ALT-000001#ANL-0001") is None and store.get("missing") is None
