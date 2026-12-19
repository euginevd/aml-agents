"""A minimal driver for the agents against the stubs: triage, up to three rounds of investigators, drafter,
source checks and checker. The real orchestration is the Step Functions workflow (phase 6); this only proves
the agents work end to end."""

from typing import Any

import aml_agent_checker
import aml_agent_diligence
import aml_agent_drafter
import aml_agent_screening
import aml_agent_transactions
import aml_agent_triage
from aml_stubs.app import Bank
from aml_stubs.knowledge import LocalKnowledgeBase
from aml_stubs.model import MODEL_ID, ModelDouble
from aml_stubs.transport import InProcessTransport
from aml_tools.gateway import ToolGateway
from aml_tools.scope import Scope

INVESTIGATORS = {
    "diligence": aml_agent_diligence,
    "transactions": aml_agent_transactions,
    "screening": aml_agent_screening,
}
TRACE = "6748a1c00123456789abcdef01234567"


def work(bank: Bank, alert_id: str, analyst: str = "ANL-0001", rounds: int = 3) -> dict[str, Any]:
    audit: list[dict[str, Any]] = []
    transport = InProcessTransport(bank)
    kb = LocalKnowledgeBase()
    base = Scope(alert_id, analyst, TRACE)

    def gw(caller: str, scope: Scope) -> ToolGateway:
        return ToolGateway(caller, scope, transport, "2026-11-30", kb=kb, audit=audit.append)

    wf = gw("aml-workflow", base)
    alert = wf.call_or_raise("read_alert", {"alert_id": alert_id})
    scope = Scope(alert_id, analyst, TRACE, frozenset({alert["customer_id"]}), frozenset(alert["account_ids"]))
    wf.scope = scope
    customer = wf.call_or_raise("customer_summary", {"customer_id": alert["customer_id"]})
    guidance = wf.call_or_raise("policy_search", {"query": alert["rule_description"]})["passages"]
    plan, _ = aml_agent_triage.run(alert, customer, guidance, ModelDouble(), MODEL_ID)
    findings: list[dict[str, Any]] = []
    new = {"customers": sorted(scope.customers), "accounts": sorted(scope.accounts)}
    tokens = dict.fromkeys(INVESTIGATORS, 0)
    for rnd in range(1, rounds + 1):
        if not new["customers"] and not new["accounts"]:
            break
        leads: list[dict[str, Any]] = []
        for name, mod in INVESTIGATORS.items():
            task = {
                "alert": {
                    k: alert[k]
                    for k in ("alert_id", "alert_type", "raised_at", "customer_id", "account_ids", "transaction_ids")
                },
                "round": rnd,
                "checks": plan["checks"][name],
                "scope": {"customers": sorted(scope.customers), "accounts": sorted(scope.accounts)},
                "new_this_round": new,
                "tool_calls_allowed": 15,
            }
            doc, usage, _ = mod.run(task, gw(name, scope), ModelDouble(), tokens[name], MODEL_ID)
            tokens[name] += usage.tokens
            findings.append(doc)
            leads += doc["leads"]
        customers = {x["id"] for x in leads if x["kind"] == "customer"} - scope.customers
        accounts = {x["id"] for x in leads if x["kind"] == "account"} - scope.accounts
        for c in sorted(customers):
            wf.scope = wf.scope.with_leads({c}, set())
            r = wf.call("customer_summary", {"customer_id": c})
            if r["ok"]:
                accounts |= set(r["result"]["account_ids"]) - scope.accounts
        scope = scope.with_leads(customers, accounts)
        wf.scope = scope
        new = {"customers": sorted(customers), "accounts": sorted(accounts)}
    narrative = wf.call_or_raise("policy_search", {"query": "AUSTRAC narrative grounds for suspicion"})["passages"]
    draft, _ = aml_agent_drafter.run(alert_id, plan, findings, narrative, ModelDouble(), model_id=MODEL_ID)
    by_id = {f["id"]: f for d in findings for f in d["findings"]}
    checks = {fid: wf.call_or_raise("source_record_check", {"source": f["source"]}) for fid, f in by_id.items()}
    verdict, _ = aml_agent_checker.run(draft, findings, plan, checks, ModelDouble(), MODEL_ID)
    return {
        "plan": plan,
        "findings": findings,
        "draft": draft,
        "verdict": verdict,
        "audit": audit,
        "source_checks": checks,
        "scope": scope,
        "tokens": tokens,
    }
