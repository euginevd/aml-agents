"""Runs one agent step with Strands: a single model call (Triage, Drafter, Checker) or an investigator's tool loop
(Diligence, Transactions, Screening). Code, not the model, fills in IDs, versions and status, and checks the output
before anything is passed on."""

import json
import re
import threading
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any, Protocol, cast

from aml_shared import schemas
from strands import Agent
from strands.models.model import Model
from strands.tools.tools import PythonAgentTool
from strands.types.exceptions import EventLoopException

from aml_runtime.config import AgentConfig
from aml_runtime.models import CappedModel, LimitReached
from aml_runtime.output import OutputFailed, extract_json, retry_message

PREFIX = {"diligence": "DIL", "transactions": "TXN", "screening": "SCR"}
NOT_DONE_ERRORS = {"check_not_done", "not_visible", "not_found"}
FINAL = (
    "You have reached your limit for this round. Don't call any more tools. Give your findings so far now, "
    "in the same JSON format, in one ```json block."
)
EXTRA_MODEL_CALLS = 5
MAX_FINDINGS = 60
MAX_NOT_DONE = 10
LEAD_ID = re.compile(r"^(CUS|ACC)-[0-9]{6}$")
# What the workflow says is left of the alert's and this agent's token budget for this step (decision 0081). The
# agent's own cap in agent.yaml still holds; the smaller one wins.
TOKEN_BUDGET: ContextVar[int | None] = ContextVar("token_budget", default=None)


def _capped(cap: int) -> int:
    budget = TOKEN_BUDGET.get()
    return max(min(cap, budget) if budget is not None else cap, 0)


class ToolPort(Protocol):
    def tool_specs(self) -> list[dict[str, Any]]: ...

    def call(self, name: str, args: dict[str, Any]) -> dict[str, Any]: ...


@dataclass
class Usage:
    tokens: int = 0
    model_calls: int = 0
    tool_calls: int = 0

    def as_dict(self) -> dict[str, int]:
        return {"tokens": self.tokens, "model_calls": self.model_calls, "tool_calls": self.tool_calls}


@dataclass
class ToolLog:
    limit: int
    calls: list[dict[str, Any]] = field(default_factory=list)
    limit_hit: bool = False
    reserved: int = 0
    seen: set[str] = field(default_factory=set)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def reserve(self) -> bool:
        """Strands may run a batch of tool calls at once, so the count is taken under a lock."""
        with self.lock:
            if self.reserved >= self.limit:
                self.limit_hit = True
                return False
            self.reserved += 1
            return True


def wrap_tools(port: ToolPort, allowed: tuple[str, ...], log: ToolLog) -> list[Any]:
    """Strands tools that go through the gateway. The model sees only its own tools, and every call counts."""
    out: list[Any] = []
    for spec in port.tool_specs():
        if spec["name"] not in allowed:
            continue

        def fn(tool_use: Any, _name: str = spec["name"], **_: Any) -> dict[str, Any]:
            args = dict(tool_use.get("input") or {})
            if not log.reserve():
                result: dict[str, Any] = {
                    "ok": False,
                    "error": "limit",
                    "detail": "Tool call limit for this round reached. Give your findings.",
                }
            else:
                result = port.call(_name, args)
                if result["ok"]:
                    log.seen |= returned_ids(result.get("result"))
                log.calls.append(
                    {
                        "tool": _name,
                        "args": args,
                        "ok": result["ok"],
                        "error": result.get("error"),
                        "detail": result.get("detail"),
                    }
                )
            return {
                "toolUseId": tool_use["toolUseId"],
                "status": "success" if result["ok"] else "error",
                "content": [{"json": result}],
            }

        tool_spec: Any = {
            "name": spec["name"],
            "description": spec["description"],
            "inputSchema": {"json": spec["inputSchema"]},
        }
        out.append(PythonAgentTool(spec["name"], tool_spec, cast(Any, fn)))
    return out


def returned_ids(x: Any, out: set[str] | None = None) -> set[str]:
    """Customer and account IDs a bank system returned in structured fields. Quoted free text (a payment reference,
    a note, an article) is skipped, so an ID planted in text can't become a lead."""
    out = set() if out is None else out
    if isinstance(x, dict):
        if "untrusted_text" in x:
            return out
        for v in x.values():
            returned_ids(v, out)
    elif isinstance(x, list):
        for v in x:
            returned_ids(v, out)
    elif isinstance(x, str) and LEAD_ID.match(x):
        out.add(x)
    return out


def _message(intro: str, payload: dict[str, Any]) -> str:
    return f"{intro}\n\n```json\n{json.dumps(payload, indent=1, sort_keys=True)}\n```"


def _ask(agent: Agent, text: str) -> str:
    try:
        return str(agent(text))
    except EventLoopException as e:
        cause = e.__cause__ or e.__context__
        if isinstance(cause, LimitReached) or "LimitReached" in repr(cause):
            raise LimitReached(str(e)) from e
        raise


def single_call(
    cfg: AgentConfig,
    model: Model,
    intro: str,
    payload: dict[str, Any],
    finish: Callable[[dict[str, Any]], dict[str, Any]],
    check: Callable[[dict[str, Any]], list[str]] | None = None,
    token_cap: int | None = None,
) -> tuple[dict[str, Any], Usage]:
    """One model call, plus one more if the answer fails its checks (Application 9). Raises OutputFailed after that."""
    cap = cfg.tokens_per_alert if token_cap is None else token_cap  # an explicit 0 means no model call
    capped = CappedModel(model, token_cap=_capped(cap), max_calls=2)
    agent = Agent(model=capped, system_prompt=cfg.prompt, callback_handler=None, name=cfg.name)
    text = _ask(agent, _message(intro, payload))
    problems: list[str] = []
    for attempt in (1, 2):
        try:
            doc = finish(extract_json(text))
            problems = schemas.errors(cfg.output_schema, doc) + (check(doc) if check else [])
        except (ValueError, KeyError, TypeError) as e:
            problems = [f"couldn't read the answer: {e}"]
        if not problems:
            return doc, Usage(capped.tokens, capped.calls, 0)
        if attempt == 1:
            try:
                text = _ask(agent, retry_message(problems))
            except LimitReached:
                break
    raise OutputFailed(f"{cfg.name}: {problems[:5]}", Usage(capped.tokens, capped.calls, 0).as_dict())


def investigate(
    cfg: AgentConfig,
    model: Model,
    port: ToolPort,
    task: dict[str, Any],
    tokens_used: int = 0,
    model_id: str | None = None,
    tool_limit: int | None = None,
) -> tuple[dict[str, Any], Usage, ToolLog]:
    """An investigator's round: loop through tools until the plan's checks are covered or a limit stops it.
    The limit is enforced here whatever the model was told (`tool_limit` overrides it for tests)."""
    rnd = int(task["round"])
    log = ToolLog(limit=tool_limit or int(task.get("tool_calls_allowed", cfg.tool_calls_per_round)))
    capped = CappedModel(
        model, token_cap=_capped(cfg.tokens_per_alert - tokens_used), max_calls=log.limit + EXTRA_MODEL_CALLS
    )
    tools = wrap_tools(port, cfg.tools, log)
    agent = Agent(model=capped, system_prompt=cfg.prompt, tools=tools, callback_handler=None, name=cfg.name)
    limited = False
    text = ""
    try:
        text = _ask(agent, _message("Investigate your part of this alert. Your task:", task))
    except LimitReached:
        limited = True
    if limited or log.limit_hit:
        limited = True
        capped.allow_final = True
        try:
            text = _ask(agent, FINAL)
        except LimitReached:
            text = ""

    def finish(raw: dict[str, Any]) -> dict[str, Any]:
        return _finish_findings(cfg, task, raw, log, limited, model_id)

    doc: dict[str, Any] | None = None
    problems: list[str] = []
    for attempt in (1, 2):
        try:
            doc = finish(extract_json(text))
            problems = schemas.errors("findings", doc) + check_findings(doc, cfg.name, rnd)
        except (ValueError, KeyError, TypeError) as e:
            problems = [f"couldn't read the answer: {e}"]
        if not problems:
            break
        if attempt == 1:
            capped.allow_final = True
            try:
                text = _ask(agent, retry_message(problems))
            except LimitReached:
                break
    if problems or doc is None:
        doc = empty_findings(
            cfg,
            task,
            "failed" if not limited else "incomplete",
            "output failed its checks twice" if not limited else "step limit or token cap reached",
            model_id,
        )
    usage = Usage(capped.tokens, capped.calls, len(log.calls))
    return doc, usage, log


def _finish_findings(
    cfg: AgentConfig, task: dict[str, Any], raw: dict[str, Any], log: ToolLog, limited: bool, model_id: str | None
) -> dict[str, Any]:
    findings = [f | {"agent": cfg.name} for f in raw.get("findings", [])]
    not_done = list(raw.get("checks_not_done", []))
    # A lead widens the next round's scope, so it must be an ID a bank system returned this round (decision 0048).
    raw_leads = [x for x in raw.get("leads", []) if isinstance(x, dict)]
    leads = [x for x in raw_leads if x.get("id") in log.seen]
    dropped = [x.get("id") for x in raw_leads if x.get("id") not in log.seen]
    questions = [
        f"Lead {i} was dropped: no tool returned it this round, so it may have come from untrusted text."
        for i in dropped
    ]
    questions += list(raw.get("open_questions", []))
    for c in log.calls:
        if c["error"] in NOT_DONE_ERRORS:
            reason = {
                "not_visible": "the record is hidden from the assigned analyst",
                "not_found": "the record wasn't found",
            }.get(c["error"], "the system didn't answer after a retry")
            not_done.append({"check": c["tool"], "reason": f"{reason} ({json.dumps(c['args'])})"[:300]})
    if limited:
        not_done.append({"check": "step_limit", "reason": "the step limit or token cap stopped the agent early"})
    if len(findings) > MAX_FINDINGS:
        limited = True
        not_done.append(
            {
                "check": "findings_cut",
                "reason": f"{len(findings) - MAX_FINDINGS} findings past the limit of {MAX_FINDINGS} were left out",
            }
        )
    status = "incomplete" if limited or not findings else "complete"
    return {
        "schema": "findings.v1",
        "alert_id": task["alert"]["alert_id"],
        "agent": cfg.name,
        "round": task["round"],
        "status": status,
        "findings": findings[:MAX_FINDINGS],
        "leads": leads[:20],
        "open_questions": questions[:10],
        "checks_not_done": _cap(_dedupe(not_done)),
        "produced_by": cfg.produced_by(model_id),
    }


def _cap(not_done: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The schema holds ten. Past that the tenth says how many more, so no missing check is dropped silently."""
    if len(not_done) <= MAX_NOT_DONE:
        return not_done
    more = len(not_done) - MAX_NOT_DONE + 1
    names = ", ".join(str(c.get("check")) for c in not_done[MAX_NOT_DONE - 1 :])
    return [
        *not_done[: MAX_NOT_DONE - 1],
        {"check": "more_not_done", "reason": f"{more} more checks not done: {names}"[:300]},
    ]


def _dedupe(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen, out = set(), []
    for i in items:
        key = (i.get("check"), i.get("reason"))
        if key not in seen:
            seen.add(key)
            out.append(i)
    return out


def check_findings(doc: dict[str, Any], agent: str, rnd: int) -> list[str]:
    """Rules the schema can't hold: ID prefix and round, unique IDs, and every lead coming from a finding."""
    problems = []
    ids = [f["id"] for f in doc["findings"]]
    want = f"F-{PREFIX[agent]}-{rnd}-"
    problems += [f"finding {i} should start {want}" for i in ids if not i.startswith(want)]
    if len(set(ids)) != len(ids):
        problems.append("finding IDs must be unique")
    problems += [
        f"lead {lead['id']} cites {lead['from_finding']}, which isn't one of your findings"
        for lead in doc["leads"]
        if lead["from_finding"] not in ids
    ]
    return problems


def empty_findings(
    cfg: AgentConfig, task: dict[str, Any], status: str, reason: str, model_id: str | None = None
) -> dict[str, Any]:
    """What the workflow gets when an agent couldn't produce findings: never read as nothing found."""
    checks = task.get("checks") or [{"id": "all_checks"}]
    return {
        "schema": "findings.v1",
        "alert_id": task["alert"]["alert_id"],
        "agent": cfg.name,
        "round": task["round"],
        "status": status,
        "findings": [],
        "leads": [],
        "open_questions": [],
        "checks_not_done": [{"check": c["id"][:64], "reason": reason} for c in checks][:10],
        "produced_by": cfg.produced_by(model_id),
    }
