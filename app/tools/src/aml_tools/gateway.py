"""One door for every tool call, the same locally and behind AgentCore Gateway.

Order of checks: the tool exists and is on the caller's list, the arguments match its schema, the Cedar policy
allows it (with the scope check as context), then the call runs on behalf of the analyst. Every call is audited
with agent, analyst and trace ID. A refusal is audited as an alarm (spec Operations 2) and comes back to the
caller as a result, so an agent can record the check as not done instead of crashing.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import jsonschema

from aml_tools import policy
from aml_tools.scope import Scope
from aml_tools.tools import AGENT_TOOLS, TOOLS, WORKFLOW_TOOLS, KnowledgeBase, OutOfScope, ToolContext
from aml_tools.transport import Denied, NotFound, SystemError_, Transport

AuditSink = Callable[[dict[str, Any]], None]
WORKFLOW = "aml-workflow"


class ToolDenied(Exception):
    """Raised only by `call_or_raise`, for workflow steps where a refusal must stop the step."""


def _loggable(args: dict[str, Any]) -> dict[str, Any]:
    """IDs and dates only. A cited value can be a name or a quoted note, so it stays out of the logs; the package
    goes to the case system, not the log."""
    out = {k: v for k, v in args.items() if k not in ("package", "task_token")}
    if isinstance(out.get("source"), dict):
        out["source"] = {k: v for k, v in out["source"].items() if k != "value"}
    return out


def allowed_tools(caller: str) -> list[str]:
    return WORKFLOW_TOOLS if caller == WORKFLOW else AGENT_TOOLS.get(caller, [])


@dataclass
class ToolGateway:
    caller: str
    scope: Scope
    transport: Transport
    as_of: str
    kb: KnowledgeBase | None = None
    audit: AuditSink = field(default=lambda record: None)
    sleep: Callable[[float], None] | None = None
    calls: int = 0

    def context(self) -> ToolContext:
        return ToolContext(self.caller, self.scope, self.transport, self.as_of, self.kb, self.sleep)

    def tool_specs(self) -> list[dict[str, Any]]:
        """The MCP tool list this caller sees. An agent never sees tools it can't call."""
        return [TOOLS[n].mcp() for n in allowed_tools(self.caller)]

    def widen(self, customers: set[str], accounts: set[str]) -> None:
        """The workflow adds leads between rounds. Agents can't call this; they only raise leads in findings."""
        self.scope = self.scope.with_leads(customers, accounts)

    def call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        self.calls += 1
        started = time.monotonic()
        record: dict[str, Any] = {
            "tool": name,
            "agent": self.caller,
            "analyst": self.scope.analyst_id,
            "trace_id": self.scope.trace_id,
            "alert_id": self.scope.alert_id,
            "args": _loggable(args),
        }
        result = self._call(name, args)
        record |= {
            "outcome": "ok" if result["ok"] else result["error"],
            "alarm": result.get("error") in {"denied_by_policy", "out_of_scope", "bad_arguments"},
            "ms": round((time.monotonic() - started) * 1000),
        }
        self.audit(record)
        return result

    def call_or_raise(self, name: str, args: dict[str, Any]) -> Any:
        result = self.call(name, args)
        if not result["ok"]:
            raise ToolDenied(f"{name}: {result['error']}: {result.get('detail', '')}")
        return result["result"]

    def _call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        tool = TOOLS.get(name)
        if tool is None:
            return {"ok": False, "error": "bad_arguments", "detail": f"no tool called {name}"}
        try:
            jsonschema.validate(args, tool.input_schema)
        except jsonschema.ValidationError as e:
            return {"ok": False, "error": "bad_arguments", "detail": e.message[:300]}
        in_scope = tool.in_scope(self.scope, args)
        # Cedar decides; the tool list is a second, independent check that has to agree.
        if not policy.allowed(
            self.caller,
            name,
            self.scope.alert_id,
            in_scope=in_scope,
            analyst=self.scope.analyst_id,
            trace_id=self.scope.trace_id,
        ) or (name not in allowed_tools(self.caller)):
            error = "out_of_scope" if not in_scope else "denied_by_policy"
            return {"ok": False, "error": error, "detail": f"{name} isn't allowed here"}
        try:
            return {"ok": True, "result": tool.fn(self.context(), **args)}
        except OutOfScope as e:
            return {"ok": False, "error": "out_of_scope", "detail": str(e)}
        except Denied:
            return {
                "ok": False,
                "error": "not_visible",
                "detail": "the bank system won't show this record to the "
                "assigned analyst, so the agent can't see it either",
            }
        except NotFound as e:
            return {"ok": False, "error": "not_found", "detail": str(e)}
        except SystemError_ as e:
            return {"ok": False, "error": "check_not_done", "detail": f"system unavailable after a retry: {e}"}
        except ValueError as e:
            return {"ok": False, "error": "bad_arguments", "detail": str(e)}
