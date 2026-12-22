"""The workflow's Lambda steps. Each takes the small state Step Functions passes and returns the next state;
documents go to the run store. Whatever fails, the alert reaches the analyst with a banner saying what's missing
(spec Application 9)."""

import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any, Protocol

from aml_shared import schemas
from aml_shared.hashing import sha256
from aml_tools.scope import Scope

from aml_workflow import metrics, review
from aml_workflow.flags import Flags
from aml_workflow.invoke import AgentInvoker, AgentOutputFailed
from aml_workflow.store import RunStore, run_prefix

INVESTIGATORS = ["diligence", "transactions", "screening"]
WORKFLOW = "aml-workflow"
GRANT_MINUTES = 20
LATE_WAIT_SECONDS = 86400


class KillSwitchOn(Exception):
    pass


class AlertTypeOff(Exception):
    pass


class BusinessLineOff(Exception):
    pass


class TimeBudgetExceeded(Exception):
    pass


class TriageFailed(Exception):
    pass


class StepFailed(Exception):
    """A workflow tool refused or failed after its retry."""


class Gateway(Protocol):
    scope: Scope

    def call(self, name: str, args: dict[str, Any]) -> dict[str, Any]: ...


class GrantWriter(Protocol):
    def put(self, grant_id: str, grant: dict[str, Any]) -> None: ...

    def delete(self, grant_id: str) -> None: ...


class RunClaims(Protocol):
    def claim(self, key: str, owner: str, until: float, now: float) -> bool:
        """True if `owner` now holds `key`, or already did; False if another owner holds it. A claim lapses at
        `until`, whether or not the store has deleted it yet (DynamoDB's TTL deletes it days later, if at all)."""
        ...


class MemoryClaims:
    def __init__(self) -> None:
        self.held: dict[str, tuple[str, float]] = {}

    def claim(self, key: str, owner: str, until: float, now: float) -> bool:
        held = self.held.get(key)
        if held is not None and held[0] != owner and held[1] > now:
            return False
        self.held[key] = (owner, until)
        return True


@dataclass
class Deps:
    store: RunStore
    flags: Callable[[], Flags]
    workflow_tools: Callable[[Scope], Gateway]
    invoker: AgentInvoker
    grants: GrantWriter
    now: Callable[[], datetime] = lambda: datetime.now(UTC)
    emit: Callable[[dict[str, Any]], None] = lambda line: None
    environment: str = "local"
    claims: RunClaims = field(default_factory=MemoryClaims)
    setup: dict[str, Any] | None = None


def _iso(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _scope(state: dict[str, Any]) -> Scope:
    run = state["run"]
    sc = state.get("scope") or {"customers": [], "accounts": []}
    return Scope(
        run["alert_id"], run["analyst_id"], run["trace_id"], frozenset(sc["customers"]), frozenset(sc["accounts"])
    )


def _tool(deps: Deps, state: dict[str, Any], name: str, args: dict[str, Any]) -> Any:
    result = deps.workflow_tools(_scope(state)).call(name, args)
    if not result["ok"]:
        raise StepFailed(f"{name}: {result['error']}: {result.get('detail', '')}")
    return result["result"]


def _key(state: dict[str, Any], name: str) -> str:
    return run_prefix(state["run"]["alert_id"], state["run"]["trace_id"]) + name


def guard(deps: Deps, state: dict[str, Any], agent: str | None = None) -> Flags:
    """Before any agent step: the kill switch and the alert type's switch (read fresh), and the time budget."""
    flags = deps.flags()
    if not flags.on("agents_enabled"):
        raise KillSwitchOn("the agents were switched off")
    if not flags.on(f"alert_type_{state['run']['alert_type']}_enabled"):
        raise AlertTypeOff(f"the agents were switched off for {state['run']['alert_type']} alerts")
    if not flags.business_line_on(state["run"]["business_line"]):
        raise BusinessLineOff(f"the agents were switched off for the {state['run']['business_line']} business line")
    if deps.now() > _parse(state["run"]["budget_until"]):
        raise TimeBudgetExceeded(f"past the {state['run']['minutes_per_alert']}-minute budget")
    return flags


# What a run uses when the flags can't be read at intake: the agents off, and the defaults in flags/definitions.yaml
# for the limits a manual package still needs.
NO_FLAGS = Flags(
    {
        "agents_enabled": {"enabled": False},
        "rollout_stage": {"enabled": True, "value": "shadow"},
        "minutes_per_alert": {"enabled": True, "value": 15},
        "investigation_rounds": {"enabled": True, "value": 3},
        "tool_calls_per_round": {"enabled": True, "value": 15},
        "tokens_per_agent": {"enabled": True, "value": 60000},
        "tokens_per_alert": {"enabled": True, "value": 250000},
        "checker_retries": {"enabled": True, "value": 2},
        "review_words_per_minute": {"enabled": True, "value": 240},
        "review_min_seconds": {"enabled": True, "value": 60},
    }
)


# Intake ------------------------------------------------------------------------------------------------------
def trace_id(execution: str) -> str:
    """The run's trace ID, from its execution name, so a retried intake starts the same trace (decision 0085)."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"aml-agents:workflow:{execution}").hex


def intake(deps: Deps, params: dict[str, Any]) -> dict[str, Any]:
    """`params` is {"event", "execution", "started_at"}: the alert.assigned event, and the Step Functions
    execution's name and start time. A retry of this step returns the same run: the trace ID and the clock both
    come from the execution, not from this attempt (decision 0085)."""
    event = params["event"]
    schemas.validate("intake-event", event)
    d = event["detail"]
    now = _parse(params["started_at"]) if params.get("started_at") else deps.now()
    deadline = _parse(d["deadline_at"])
    # EventBridge delivers at least once, and the case system may send an event twice. One execution per alert and
    # analyst: a repeat ends at once, and a retry of this step inside the same execution still holds the claim.
    claim = f"run#{d['alert_id']}#{d['assigned_analyst_id']}"
    until = (deadline + timedelta(days=2)).timestamp()
    if not deps.claims.claim(claim, params["execution"], until, deps.now().timestamp()):
        deps.emit(metrics.duplicate_run(deps.environment, d["alert_id"]))
        return {"mode": "duplicate", "alert_id": d["alert_id"]}
    try:
        flags = deps.flags()
    except Exception:
        # The claim is already held, so failing here would leave the alert with no run and no package.
        flags = NO_FLAGS
    minutes = int(flags.value("minutes_per_alert"))
    run = {
        "alert_id": d["alert_id"],
        "alert_type": d["alert_type"],
        "business_line": d["business_line"],
        "analyst_id": d["assigned_analyst_id"],
        "raised_at": d["raised_at"],
        "deadline_at": d["deadline_at"],
        "trace_id": trace_id(params["execution"]),
        "started_at": _iso(now),
        "budget_until": _iso(now + timedelta(minutes=minutes)),
        "minutes_per_alert": minutes,
        "rollout_stage": flags.value("rollout_stage"),
        "max_rounds": int(flags.value("investigation_rounds")),
        "tool_calls_per_round": int(flags.value("tool_calls_per_round")),
        "tokens_per_agent": int(flags.value("tokens_per_agent")),
        "tokens_per_alert": int(flags.value("tokens_per_alert")),
        "checker_retries": int(flags.value("checker_retries")),
        "review_words_per_minute": int(flags.value("review_words_per_minute")),
        "review_min_seconds": int(flags.value("review_min_seconds")),
    }
    reasons = []
    if flags is NO_FLAGS:
        reasons.append("The agents' switches couldn't be read: work this alert by hand.")
    elif not flags.on("agents_enabled"):
        reasons.append("The agents are switched off: work this alert by hand.")
    elif not flags.on(f"alert_type_{d['alert_type']}_enabled"):
        reasons.append("The agents don't work this alert type yet: work this alert by hand.")
    elif not flags.business_line_on(d["business_line"]):
        reasons.append("The agents don't work this business line yet: work this alert by hand.")
    elif not flags.on("agent_triage_enabled"):
        reasons.append("Triage is switched off: work this alert by hand.")
    # The task token waits until one day after the SMR deadline (Application 10). An alert that arrives later than that
    # still gives the analyst a day: the report is late either way, and a shorter wait would end the run before
    # anyone could act on it (decision 0085).
    wait = max(int((deadline + timedelta(days=1) - now).total_seconds()), LATE_WAIT_SECONDS)
    return {
        "run": run,
        "mode": "manual" if reasons else "agents",
        "reasons": reasons,
        "round": 1,
        "attempt": 1,
        "wait_seconds": wait,
        "usage": {"tokens": 0, "tool_calls": 0, "agent_tokens": {}},
    }


# Triage ------------------------------------------------------------------------------------------------------
def triage(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    flags = guard(deps, state)
    run = state["run"]
    alert = _tool(deps, state, "read_alert", {"alert_id": run["alert_id"]})
    scope = {"customers": [alert["customer_id"]], "accounts": sorted(alert["account_ids"])}
    state = state | {"scope": scope}
    customer = _tool(deps, state, "customer_summary", {"customer_id": alert["customer_id"]})
    guidance = []
    if flags.on("knowledge_base"):
        guidance = _tool(deps, state, "policy_search", {"query": f"{alert['alert_type']} {alert['rule_description']}"})[
            "passages"
        ]
    try:
        res = deps.invoker(
            {
                "agent": "triage",
                "trace_id": run["trace_id"],
                "token_budget": token_budget(state, "triage"),
                "input": {"alert": alert, "customer": customer, "guidance": guidance},
            },
            None,
        )
    except AgentOutputFailed as e:
        raise TriageFailed(str(e)) from e
    deps.store.put(_key(state, "plan.json"), res["output"])
    deps.store.put(
        _key(state, "alert.json"),
        {k: alert[k] for k in ("alert_id", "alert_type", "raised_at", "customer_id", "account_ids", "transaction_ids")},
    )
    return _add_usage(state | {"new": scope}, "triage", res["usage"])


def token_budget(state: dict[str, Any], agent: str, share: int = 1) -> int:
    """Tokens this agent may use in this step: what's left of its own cap and of the alert's, whichever is smaller.
    Investigators run side by side, so each gets a third of what's left of the alert (decision 0081)."""
    run, usage = state["run"], state["usage"]
    agent_left = int(run["tokens_per_agent"]) - int(usage["agent_tokens"].get(agent, 0))
    alert_left = (int(run["tokens_per_alert"]) - int(usage["tokens"])) // share
    return max(min(agent_left, alert_left), 0)


BUDGET_SPENT_REASON = "the alert's token cap was reached before this step"


def _add_usage(state: dict[str, Any], agent: str, usage: dict[str, int]) -> dict[str, Any]:
    u = dict(state["usage"])
    u["tokens"] += usage.get("tokens", 0)
    u["tool_calls"] += usage.get("tool_calls", 0)
    u["agent_tokens"] = dict(u["agent_tokens"]) | {agent: u["agent_tokens"].get(agent, 0) + usage.get("tokens", 0)}
    return state | {"usage": u}


# Investigators -----------------------------------------------------------------------------------------------
def investigate(deps: Deps, params: dict[str, Any]) -> dict[str, Any]:
    """One investigator, one round. Its own failures become a findings document marked failed or incomplete;
    only a kill switch, the time budget or an unavailable model stops the run."""
    state, agent = params["state"], params["agent"]
    flags = guard(deps, state)
    run, rnd = state["run"], state["round"]
    plan = deps.store.get(_key(state, "plan.json"))
    alert = deps.store.get(_key(state, "alert.json"))
    task = {
        "alert": alert,
        "round": rnd,
        "checks": plan["checks"][agent],
        "scope": state["scope"],
        "new_this_round": state["new"],
        "tool_calls_allowed": run["tool_calls_per_round"],
    }
    key = _key(state, f"findings/{rnd}-{agent}.json")
    used = state["usage"]["agent_tokens"].get(agent, 0)
    if not flags.on(f"agent_{agent}_enabled"):
        doc = _not_done(run, agent, rnd, plan, f"{agent.capitalize()} is switched off")
        deps.store.put(key, doc)
        return {"agent": agent, "status": doc["status"], "leads": [], "usage": {}}
    budget = token_budget(state, agent, share=len(INVESTIGATORS))
    if budget <= 0:
        doc = _not_done(run, agent, rnd, plan, BUDGET_SPENT_REASON)
        deps.store.put(key, doc)
        return {"agent": agent, "status": doc["status"], "leads": [], "usage": {}}
    grant_id = uuid.uuid4().hex
    now = deps.now()
    deps.grants.put(
        grant_id,
        {
            "caller": agent,
            "alert_id": run["alert_id"],
            "analyst_id": run["analyst_id"],
            "trace_id": run["trace_id"],
            "customers": state["scope"]["customers"],
            "accounts": state["scope"]["accounts"],
            "as_of": run["raised_at"][:10],
            "expires_at": (now + timedelta(minutes=GRANT_MINUTES)).timestamp(),
        },
    )
    try:
        res = deps.invoker(
            {
                "agent": agent,
                "trace_id": run["trace_id"],
                "grant_id": grant_id,
                "tokens_used": used,
                "token_budget": budget,
                "input": {"task": task},
            },
            _scope(state),
        )
        doc, usage = res["output"], res["usage"]
    except AgentOutputFailed as e:
        doc, usage = _not_done(run, agent, rnd, plan, f"output failed its checks twice: {e}"[:300], "failed"), e.usage
    finally:
        # The grant ends with the step (Application 6); the table's TTL is only the backstop.
        deps.grants.delete(grant_id)
    deps.store.put(key, doc)
    return {"agent": agent, "status": doc["status"], "leads": doc["leads"], "usage": usage}


def _not_done(
    run: dict[str, Any], agent: str, rnd: int, plan: dict[str, Any], reason: str, status: str = "incomplete"
) -> dict[str, Any]:
    from aml_runtime.config import load

    return {
        "schema": "findings.v1",
        "alert_id": run["alert_id"],
        "agent": agent,
        "round": rnd,
        "status": status,
        "findings": [],
        "leads": [],
        "open_questions": [],
        "checks_not_done": [{"check": c["id"], "reason": reason[:300]} for c in plan["checks"][agent]][:10],
        "produced_by": load(agent).produced_by(),
    }


def leads(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    """Between rounds: accept leads, widen the scope (a customer brings their accounts, decision 0048), and
    decide whether another round is needed."""
    results = state.pop("round_results")
    for r in results:
        state = _add_usage(state, r["agent"], r["usage"]) if r["usage"] else state
    scope = _scope(state)
    customers = {x["id"] for r in results for x in r["leads"] if x["kind"] == "customer"} - scope.customers
    accounts = {x["id"] for r in results for x in r["leads"] if x["kind"] == "account"} - scope.accounts
    wider = scope.with_leads(customers, set())
    for c in sorted(customers):
        res = deps.workflow_tools(wider).call("customer_summary", {"customer_id": c})
        if res["ok"]:
            accounts |= set(res["result"]["account_ids"]) - scope.accounts
    scope = scope.with_leads(customers, accounts)
    nxt = state["round"] + 1
    over_budget = state["usage"]["tokens"] >= state["run"]["tokens_per_alert"]
    more = nxt <= state["run"]["max_rounds"] and bool(customers or accounts) and not over_budget
    return state | {
        "scope": {"customers": sorted(scope.customers), "accounts": sorted(scope.accounts)},
        "new": {"customers": sorted(customers), "accounts": sorted(accounts)},
        "round": nxt if more else state["round"],
        "more": more,
        "over_budget": over_budget,
    }


def _findings(deps: Deps, state: dict[str, Any]) -> list[dict[str, Any]]:
    return [deps.store.get(k) for k in deps.store.keys(_key(state, "findings/"))]


# Drafter and Checker -----------------------------------------------------------------------------------------
def draft(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    flags = guard(deps, state)
    if not flags.on("agent_drafter_enabled"):
        return state | {"draft_failed": True, "draft_reason": "The Drafter is switched off: there's no draft."}
    if token_budget(state, "drafter") <= 0:
        return state | {"draft_failed": True, "draft_reason": f"No draft: {BUDGET_SPENT_REASON}."}
    attempt = state["attempt"]
    plan = deps.store.get(_key(state, "plan.json"))
    feedback = deps.store.get(_key(state, f"verdict-{attempt - 1}.json")) if attempt > 1 else None
    guidance = []
    if flags.on("knowledge_base"):
        guidance = _tool(deps, state, "policy_search", {"query": "AUSTRAC narrative grounds for suspicion"})["passages"]
    # Haiku writes the closure when Triage reads the alert as a likely false positive and the flag is on (decision
    # 0095). It's the same Drafter, prompt and schema on a smaller model, and the Checker still checks it.
    closure = flags.haiku_closures() and plan.get("assessment") == "likely_false_positive"
    payload = {
        "agent": "drafter",
        "trace_id": state["run"]["trace_id"],
        "token_budget": token_budget(state, "drafter"),
        "model": "closure" if closure else "default",
        "input": {
            "alert_id": state["run"]["alert_id"],
            "plan": plan,
            "findings": _findings(deps, state),
            "guidance": guidance,
            "attempt": attempt,
            "feedback": feedback,
        },
    }
    try:
        res = deps.invoker(payload, None)
    except AgentOutputFailed as e:
        failed = {"draft_failed": True, "draft_reason": f"The Drafter's output failed its checks: {e}"[:300]}
        return _add_usage(state | failed, "drafter", e.usage)
    deps.store.put(_key(state, f"draft-{attempt}.json"), res["output"])
    return _add_usage(state | {"draft_failed": False, "draft_model": payload["model"]}, "drafter", res["usage"])


def check(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    flags = guard(deps, state)
    attempt = state["attempt"]
    if not flags.on("agent_checker_enabled"):
        return state | {"verdict": "skipped", "redraft": False}
    if token_budget(state, "checker") <= 0:
        return state | {"verdict": "over_budget", "redraft": False}
    d = deps.store.get(_key(state, f"draft-{attempt}.json"))
    findings = _findings(deps, state)
    gw = deps.workflow_tools(_scope(state))
    checks = {}
    for doc in findings:
        for f in doc["findings"]:
            r = gw.call("source_record_check", {"source": f["source"]})
            checks[f["id"]] = r["result"] if r["ok"] else {"matches": False, "values": [], "reason": r["error"]}
    deps.store.put(_key(state, f"source-checks-{attempt}.json"), checks)
    plan = deps.store.get(_key(state, "plan.json"))
    payload = {
        "agent": "checker",
        "trace_id": state["run"]["trace_id"],
        "token_budget": token_budget(state, "checker"),
        "input": {"draft": d, "findings": findings, "plan": plan, "source_checks": checks},
    }
    try:
        res = deps.invoker(payload, None)
    except AgentOutputFailed as e:
        return _add_usage(state | {"verdict": "error", "redraft": False}, "checker", e.usage)
    deps.store.put(_key(state, f"verdict-{attempt}.json"), res["output"])
    deps.emit(metrics.checked(deps.environment, state["run"]["alert_id"], res["output"]))
    result = res["output"]["result"]
    redraft = result == "fail" and attempt <= state["run"]["checker_retries"]
    state = _add_usage(state, "checker", res["usage"]) | {"verdict": result, "redraft": redraft}
    return state | {"attempt": attempt + 1} if redraft else state


# Package -----------------------------------------------------------------------------------------------------
NOT_DONE_BANNER = "Not done by {agent}: {check} ({reason})"


def package(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    run, attempt = state["run"], state["attempt"]
    # The switches are read once more before anything the agents made reaches the analyst: a run switched off
    # after its last agent step goes to the manual path, not to the analyst with a draft. The time budget isn't
    # checked here, so work done in time is never thrown away for the seconds it takes to save it.
    flags = deps.flags()
    if not flags.on("agents_enabled"):
        raise KillSwitchOn("the agents were switched off")
    if not flags.on(f"alert_type_{run['alert_type']}_enabled"):
        raise AlertTypeOff(f"the agents were switched off for {run['alert_type']} alerts")
    if not flags.business_line_on(run["business_line"]):
        raise BusinessLineOff(f"the agents were switched off for the {run['business_line']} business line")
    if deps.setup:
        deps.emit(metrics.setup_checked(deps.environment, deps.setup, flags.values, deps.now().date().isoformat()))
    plan = deps.store.get(_key(state, "plan.json"))
    findings = _findings(deps, state)
    d = None if state.get("draft_failed") else deps.store.get(_key(state, f"draft-{attempt}.json"))
    verdict_key = _key(state, f"verdict-{attempt}.json")
    v = deps.store.get(verdict_key) if verdict_key in deps.store.keys(verdict_key) else None
    banners = []
    for doc in findings:
        if doc["status"] != "complete":
            banners.append(f"{doc['agent'].capitalize()} round {doc['round']} is {doc['status']}.")
        banners += [
            NOT_DONE_BANNER.format(agent=doc["agent"], check=c["check"], reason=c["reason"])[:300]
            for c in doc["checks_not_done"]
        ]
    # Every finding's cited value was checked against its record before the Checker ran. One that didn't match is
    # flagged here even when the draft doesn't cite it, because the analyst reads the findings too (decision 0081).
    checked = deps.store.keys(_key(state, "source-checks-"))
    if checked:
        for fid, r in sorted(deps.store.get(checked[-1]).items()):
            if not r.get("matches"):
                banners.append(f"Finding {fid} doesn't match its source record ({r.get('reason', 'no reason')}).")
    if state.get("over_budget"):
        banners.append("The alert hit its token cap; later rounds didn't run.")
    if state.get("draft_failed"):
        banners.append(state.get("draft_reason", "There's no draft."))
    if state.get("verdict") == "skipped":
        banners.append("Not checked: the Checker is switched off, so this draft hasn't been checked.")
    elif state.get("verdict") == "over_budget":
        banners.append(f"Not checked: {BUDGET_SPENT_REASON}, so this draft hasn't been checked.")
    elif state.get("verdict") == "error":
        banners.append("The Checker's output failed its checks, so this draft hasn't been checked.")
    if state.get("verdict") == "fail":
        status = "checker_failed"
        banners.insert(0, "The Checker failed this draft after the Drafter's retries; see its reasons.")
    elif state.get("verdict") == "pass" and not banners:
        status = "ready"
    else:
        status = "incomplete"
    versions = {}
    for doc in [plan, *findings, d, v]:
        if doc:
            versions[doc["produced_by"]["agent"]] = doc["produced_by"]
    pkg = {
        "schema": "case-package.v1",
        "alert_id": run["alert_id"],
        "trace_id": run["trace_id"],
        "status": status,
        "banners": _dedupe(banners)[:20],
        "plan": plan,
        "findings": findings[-9:],
        "draft": d,
        "verdict": v,
        "versions": list(versions.values())[:6],
        "draft_hash": sha256(d) if d else None,
        "usage": {
            "tokens": state["usage"]["tokens"],
            "tool_calls": state["usage"]["tool_calls"],
            "seconds": round((deps.now() - _parse(run["started_at"])).total_seconds(), 1),
        },
        "created_at": _iso(deps.now()),
    }
    return _save(deps, state, pkg)


def _dedupe(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))


def _save(deps: Deps, state: dict[str, Any], pkg: dict[str, Any]) -> dict[str, Any]:
    schemas.validate("case-package", pkg)
    deps.store.put(_key(state, "package.json"), pkg)
    run = state["run"]
    seconds = (deps.now() - _parse(run["started_at"])).total_seconds()
    tokens = (state.get("usage") or {}).get("tokens", 0)
    deps.emit(metrics.package_saved(deps.environment, pkg, seconds, tokens, run["tokens_per_alert"]))
    _tool(
        deps,
        state,
        "save_package",
        {"alert_id": state["run"]["alert_id"], "package": pkg, "rollout_stage": state["run"]["rollout_stage"]},
    )
    return {
        "run": state["run"],
        "wait_seconds": state["wait_seconds"],
        "package_status": pkg["status"],
        "draft_hash": pkg["draft_hash"],
    }


def manual(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    """The manual path: no agents, or they failed. The analyst gets the alert with a banner and works it by hand."""
    run = state["run"]
    banners = list(state.get("reasons") or [])
    failure = state.get("failure")
    if failure:
        why = {
            "KillSwitchOn": "The agents were switched off during the run",
            "AlertTypeOff": "The agents were switched off for this alert type during the run",
            "BusinessLineOff": "The agents were switched off for this business line during the run",
            "TimeBudgetExceeded": "The agents ran out of time",
            "ReadTimeoutError": "The agents ran out of time",
            "ModelUnavailable": "The model or AgentCore was unavailable",
            "TriageFailed": "Triage couldn't produce a plan",
        }.get(failure.get("Error", ""), "The agents failed")
        banners.append(f"{why}: work this alert by hand.")
    pkg = {
        "schema": "case-package.v1",
        "alert_id": run["alert_id"],
        "trace_id": run["trace_id"],
        "status": "manual",
        "banners": banners or ["Work this alert by hand."],
        "plan": None,
        "findings": [],
        "draft": None,
        "verdict": None,
        "versions": [],
        "draft_hash": None,
        "created_at": _iso(deps.now()),
    }
    return _save(deps, state | {"scope": None}, pkg)


# The analyst -------------------------------------------------------------------------------------------------
def hold_token(deps: Deps, params: dict[str, Any]) -> dict[str, Any]:
    state = params["state"]
    _tool(deps, state, "hold_task_token", {"alert_id": state["run"]["alert_id"], "task_token": params["token"]})
    return {"held": True}


def decision_problems(state: dict[str, Any]) -> list[str]:
    """The decision that resumed the run must be for this alert, by the analyst the run was assigned to, and an
    approval must name the exact draft this run saved. The case system checks the same; this side doesn't take its
    word for it, because anything holding the task token could resume the run."""
    d, run = state["decision"], state["run"]
    problems = []
    if not isinstance(d, dict) or d.get("decision") not in {"approve", "close", "escalate", "reject"}:
        return ["the decision isn't one of approve, close, escalate or reject"]
    if d.get("alert_id") != run["alert_id"]:
        problems.append(f"the decision is for {d.get('alert_id')}, not {run['alert_id']}")
    if d.get("analyst_id") != run["analyst_id"]:
        problems.append("the decision wasn't made by the analyst this run was assigned to")
    if d["decision"] == "approve" and (state.get("draft_hash") is None or d.get("draft_hash") != state["draft_hash"]):
        problems.append("the approval doesn't name the draft this run saved")
    return problems


def decision(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    """Writes the audit record. Closing goes through the case system, which refuses it without the analyst's
    decision. A decision that doesn't match the run is recorded as refused, acts on nothing, and raises an alarm. An
    acceptance too fast to be a review also opens a supervisor check, after the decision is on record (decision
    0100); if that fails, the run fails and alarms, and a redrive opens it."""
    d = state["decision"]
    problems = decision_problems(state)
    if problems:
        record = {
            "run": state["run"],
            "package_status": state["package_status"],
            "draft_hash": state["draft_hash"],
            "decision": d,
            "refused": problems,
            "recorded_at": _iso(deps.now()),
        }
        deps.store.put(_key(state, "audit.json"), record)
        deps.emit(metrics.decision_refused(deps.environment, state["run"]["alert_id"], problems))
        return {"alert_id": state["run"]["alert_id"], "outcome": "refused"}
    if d["decision"] == "close":
        _tool(deps, state, "close_alert", {"alert_id": state["run"]["alert_id"]})
    pkg = deps.store.get(_key(state, "package.json"))
    timing = review.assess(state["run"], d, pkg)
    record = {
        "run": state["run"],
        "package_status": state["package_status"],
        "draft_hash": state["draft_hash"],
        "decision": d,
        "review": timing,
        "recorded_at": _iso(deps.now()),
    }
    deps.store.put(_key(state, "audit.json"), record)
    if timing and timing["too_fast"]:
        check = {k: timing[k] for k in ("seconds_taken", "seconds_needed")}
        _tool(deps, state, "open_supervisor_check", {"alert_id": state["run"]["alert_id"], **check})
    recommended = pkg["draft"]["recommendation"]["outcome"] if pkg and pkg.get("draft") else None
    deps.emit(metrics.decided(deps.environment, state["run"]["alert_id"], d["decision"], recommended, timing))
    return {"alert_id": state["run"]["alert_id"], "outcome": d["decision"]}


def timed_out(deps: Deps, state: dict[str, Any]) -> dict[str, Any]:
    """A day past the SMR deadline with no decision: the run ends and the alert stays open for manual work."""
    record = {
        "run": state["run"],
        "package_status": state["package_status"],
        "decision": None,
        "timed_out": True,
        "recorded_at": _iso(deps.now()),
    }
    deps.store.put(_key(state, "audit.json"), record)
    return {"alert_id": state["run"]["alert_id"], "outcome": "timed_out"}


STEPS: dict[str, Callable[[Deps, dict[str, Any]], dict[str, Any]]] = {
    "intake": intake,
    "triage": triage,
    "investigate": investigate,
    "leads": leads,
    "draft": draft,
    "check": check,
    "package": package,
    "manual": manual,
    "hold_token": hold_token,
    "decision": decision,
    "timed_out": timed_out,
}
