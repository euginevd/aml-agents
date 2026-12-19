"""Wires the four stubs together under one prefix each: /case-system, /core-banking, /customer-kyc, /screening."""

from dataclasses import dataclass

from aml_stubs.bank_systems import core_banking, customer_kyc, screening
from aml_stubs.case_system import CaseSystem, EventSink, TokenSink
from aml_stubs.http import Request, Response, Router
from aml_stubs.store import Store, default_store

PREFIXES = ["case-system", "core-banking", "customer-kyc", "screening"]


@dataclass
class Bank:
    store: Store
    case_system: CaseSystem
    core_banking: Router
    customer_kyc: Router
    screening: Router

    def route(self, system: str, req: Request) -> Response:
        handlers: dict[str, Router | CaseSystem] = {
            "case-system": self.case_system,
            "core-banking": self.core_banking,
            "customer-kyc": self.customer_kyc,
            "screening": self.screening,
        }
        return handlers[system](req)

    def __call__(self, req: Request) -> Response:
        """Routes /<system>/<path> to the right stub."""
        parts = req.path.lstrip("/").split("/", 1)
        if parts[0] not in PREFIXES:
            return Response(404, {"error": "unknown system"})
        sub = Request(req.method, "/" + (parts[1] if len(parts) > 1 else ""), req.query, req.headers, req.body)
        return self.route(parts[0], sub)


def make_bank(
    store: Store | None = None, *, on_event: EventSink | None = None, on_decision: TokenSink | None = None
) -> Bank:
    s = store or default_store()
    return Bank(
        s, CaseSystem(s, on_event=on_event, on_decision=on_decision), core_banking(s), customer_kyc(s), screening(s)
    )
