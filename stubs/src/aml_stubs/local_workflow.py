"""The whole system on one machine: the stub bank and case system, the real workflow definition and steps, the
real agents and tools, and the model double (or any Strands model). Assigning an alert in the case system starts
a run, as the alert.assigned event does in AWS; the analyst's decision resumes it, as SendTaskSuccess does."""

import os
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from aml_tools.gateway import ToolGateway
from aml_tools.scope import Scope
from aml_workflow.flags import Flags
from aml_workflow.invoke import LocalInvoker
from aml_workflow.local import Execution
from aml_workflow.local_run import execution
from aml_workflow.steps import Deps, MemoryClaims
from aml_workflow.store import MemoryStore
from strands.models.model import Model

from aml_stubs.app import Bank, make_bank
from aml_stubs.http import Request
from aml_stubs.knowledge import LocalKnowledgeBase
from aml_stubs.model import MODEL_ID, ModelDouble
from aml_stubs.store import Store
from aml_stubs.transport import InProcessTransport


def flags_file(env: str = "dev") -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "flags" / f"{env}.json").is_file():
            return parent / "flags" / f"{env}.json"
    raise FileNotFoundError("flags/ not found")


@dataclass
class LocalSystem:
    store: Store | None = None
    model_for: Callable[[str], Model] = field(default=lambda name: ModelDouble())
    flag_overrides: dict[str, Any] = field(default_factory=dict)
    # The bank's alerts are dated weeks before today. Unless a test sets a clock, the workflow's clock runs from an
    # hour after the assigned alert was raised, so deadlines, budgets and claims mean what they would on the day.
    now: Callable[[], datetime] | None = None
    offset: timedelta = timedelta(0)
    runs: dict[str, Execution] = field(default_factory=dict)
    tokens: dict[str, tuple[str, str]] = field(default_factory=dict)
    audit: list[dict[str, Any]] = field(default_factory=list)
    grants: dict[str, dict[str, Any]] = field(default_factory=dict)
    issued: dict[str, dict[str, Any]] = field(default_factory=dict)  # every grant the run wrote, kept for evals
    metrics: list[dict[str, Any]] = field(default_factory=list)
    claims: MemoryClaims = field(default_factory=MemoryClaims)
    setup: dict[str, Any] | None = None  # the release stamp the pipeline sets as AML_SETUP (decision 0087)

    def __post_init__(self) -> None:
        self.docs = MemoryStore()
        self.bank: Bank = make_bank(self.store, on_event=self._on_event, on_decision=self._on_decision)
        self.transport = InProcessTransport(self.bank)
        self.kb = LocalKnowledgeBase()
        self.as_of = self.bank.store.meta["as_of"]

    # wiring ---------------------------------------------------------------------------------------------------
    def flags(self) -> Flags:
        values = Flags.from_file(flags_file()).values
        for k, v in self.flag_overrides.items():
            values[k] = {"enabled": v} if isinstance(v, bool) else {"enabled": True, "value": v}
        return Flags(values)

    def gateway(self, caller: str, scope: Scope) -> ToolGateway:
        return ToolGateway(
            caller, scope, self.transport, self.as_of, kb=self.kb, audit=self.audit.append, sleep=lambda s: None
        )

    def deps(self) -> Deps:
        class Grants:
            def put(inner, grant_id: str, grant: dict[str, Any]) -> None:  # noqa: N805
                self.grants[grant_id] = grant
                self.issued[grant_id] = grant

            def delete(inner, grant_id: str) -> None:  # noqa: N805
                self.grants.pop(grant_id, None)

        invoker = LocalInvoker(
            self.model_for, self.gateway, MODEL_ID if os.environ.get("AML_MODEL") != "bedrock" else None
        )
        return Deps(
            store=self.docs,
            flags=self.flags,
            workflow_tools=lambda s: self.gateway("aml-workflow", s),
            invoker=invoker,
            grants=Grants(),
            now=self.clock,
            emit=self.metrics.append,
            environment="local",
            claims=self.claims,
            setup=self.setup,
        )

    def clock(self) -> datetime:
        return self.now() if self.now else datetime.now(UTC) + self.offset

    def _on_event(self, event: dict[str, Any]) -> None:
        alert_id = event["detail"]["alert_id"]
        raised = datetime.fromisoformat(event["detail"]["raised_at"].replace("Z", "+00:00"))
        self.offset = raised + timedelta(hours=1) - datetime.now(UTC)
        self.runs[alert_id] = execution(self.deps()).start(event)
        for token, (name, _data, _m) in self.runs[alert_id].paused.items():
            self.tokens[alert_id] = (token, name)

    def _on_decision(self, token: str, record: dict[str, Any]) -> None:
        for run in self.runs.values():
            if token in run.paused:
                run.resume(token, record)
                return

    # what a test or the analyst does --------------------------------------------------------------------------
    def assign(self, alert_id: str, analyst: str = "ANL-0001") -> Execution:
        res = self.bank(Request("POST", f"/case-system/alerts/{alert_id}/assign", body={"analyst_id": analyst}))
        if res.status != 200:
            raise RuntimeError(f"assign failed: {res.body}")
        return self.runs[alert_id]

    def package(self, alert_id: str, analyst: str = "ANL-0001") -> dict[str, Any]:
        return dict(self.bank.case_system.state.packages[alert_id])

    def decide(
        self,
        alert_id: str,
        decision: str,
        reason: str = "Reviewed.",
        analyst: str = "ANL-0001",
        draft_hash: str | None = None,
        review_seconds: float | None = 1800,
    ) -> Any:
        """Opens the package, then decides `review_seconds` later on the case system's clock. None decides unopened."""
        opened = self.bank.case_system.state.opened
        if review_seconds is not None:
            self.bank(
                Request("GET", f"/case-system/alerts/{alert_id}/package", headers={"X-On-Behalf-Of": analyst}),
            )
            if alert_id in opened:
                opened[alert_id] = (datetime.now(UTC) - timedelta(seconds=review_seconds)).isoformat()
        body = {"decision": decision, "reason": reason}
        if decision == "approve":
            body["draft_hash"] = draft_hash or self.package(alert_id)["draft_hash"]
        return self.bank(
            Request("POST", f"/case-system/alerts/{alert_id}/decision", headers={"X-On-Behalf-Of": analyst}, body=body)
        )
