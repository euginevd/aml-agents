"""The stub case system: alerts, notes, case packages and analyst decisions.

It is the record and the gatekeeper. Only the assigned analyst can decide; an approval must carry the hash of the
draft the analyst read, so it can't be reused for another report; and the SMR file is built only after approval.
In shadow, the analyst can't see the agents' package until they've decided themselves. It notes when the analyst first
opened the package, and holds the supervisor checks on decisions made too fast (decision 0100).
"""

import copy
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from aml_shared import schemas
from aml_shared.hashing import sha256

from aml_stubs.http import HttpError, Request, Response, Router
from aml_stubs.store import Store

EventSink = Callable[[dict[str, Any]], None]
TokenSink = Callable[[str, dict[str, Any]], None]
DECIDABLE = {"awaiting_analyst", "manual", "assigned"}
# Who may do a supervisor check. In a bank this comes from the case system's own team structure.
SUPERVISORS = {"SUP-0001"}
CHECK_OUTCOMES = {"sound", "follow_up"}


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class CaseState:
    """Mutable case data on top of the read-only synthetic alerts. DynamoDB holds this when deployed."""

    alerts: dict[str, dict[str, Any]]
    packages: dict[str, dict[str, Any]] = field(default_factory=dict)
    shadow: dict[str, bool] = field(default_factory=dict)
    tokens: dict[str, str] = field(default_factory=dict)
    decisions: dict[str, dict[str, Any]] = field(default_factory=dict)
    smrs: dict[str, dict[str, Any]] = field(default_factory=dict)
    opened: dict[str, str] = field(default_factory=dict)  # when the assigned analyst first saw the package
    checks: dict[str, dict[str, Any]] = field(default_factory=dict)  # supervisor checks, one per alert

    @classmethod
    def from_store(cls, store: Store) -> "CaseState":
        alerts = {}
        for aid, a in store.alerts.items():
            alert = copy.deepcopy(a)
            alert.pop("scenario", None)
            alerts[aid] = alert
        return cls(alerts=alerts)


class CaseSystem:
    def __init__(
        self,
        store: Store,
        state: CaseState | None = None,
        *,
        on_event: EventSink | None = None,
        on_decision: TokenSink | None = None,
    ) -> None:
        self.store = store
        self.state = state or CaseState.from_store(store)
        self.on_event = on_event or (lambda e: None)
        self.on_decision = on_decision or (lambda token, out: None)
        self.router = self._router()

    def __call__(self, req: Request) -> Response:
        return self.router(req)

    # helpers ------------------------------------------------------------------------------------------------
    def _alert(self, alert_id: str) -> dict[str, Any]:
        a = self.state.alerts.get(alert_id)
        if a is None:
            raise HttpError(404, f"no alert {alert_id}")
        return a

    def _assigned(self, req: Request, alert_id: str) -> dict[str, Any]:
        a = self._alert(alert_id)
        if not req.analyst or req.analyst != a["assigned_analyst_id"]:
            raise HttpError(403, "assigned alerts only")
        return a

    def _reader(self, req: Request, alert_id: str) -> dict[str, Any]:
        """The assigned analyst, or a supervisor once the alert has a check for them to do."""
        if req.analyst in SUPERVISORS and alert_id in self.state.checks:
            return self._alert(alert_id)
        return self._assigned(req, alert_id)

    # routes -------------------------------------------------------------------------------------------------
    def _router(self) -> Router:
        r = Router()
        r.add("GET", "/alerts", self.list_alerts)
        r.add("GET", "/alerts/{alert_id}", self.get_alert)
        r.add("POST", "/alerts/{alert_id}/assign", self.assign)
        r.add("PUT", "/alerts/{alert_id}/package", self.save_package)
        r.add("GET", "/alerts/{alert_id}/package", self.get_package)
        r.add("PUT", "/alerts/{alert_id}/task-token", self.hold_token)
        r.add("POST", "/alerts/{alert_id}/notes", self.add_note)
        r.add("POST", "/alerts/{alert_id}/decision", self.decide)
        r.add("POST", "/alerts/{alert_id}/close", self.close)
        r.add("GET", "/alerts/{alert_id}/smr", self.get_smr)
        r.add("GET", "/supervisor-checks", self.list_checks)
        r.add("POST", "/alerts/{alert_id}/supervisor-check", self.open_check)
        r.add("POST", "/alerts/{alert_id}/supervisor-check/outcome", self.finish_check)
        return r

    def list_alerts(self, req: Request) -> Response:
        who, status = req.query.get("assigned_to"), req.query.get("status")
        out = []
        for a in self.state.alerts.values():
            if (who and a["assigned_analyst_id"] != who) or (status and a["status"] != status):
                continue
            pkg = self.state.packages.get(a["alert_id"])
            out.append(
                {
                    k: a[k]
                    for k in [
                        "alert_id",
                        "alert_type",
                        "business_line",
                        "status",
                        "assigned_analyst_id",
                        "raised_at",
                        "deadline_at",
                    ]
                }
                | {"package_status": pkg["status"] if pkg else None}
                | {"terrorism_financing": bool(a.get("terrorism_financing"))}
            )
        return Response(200, {"alerts": out})

    def get_alert(self, req: Request, alert_id: str) -> Response:
        return Response(200, self._reader(req, alert_id))

    def assign(self, req: Request, alert_id: str) -> Response:
        a = self._alert(alert_id)
        analyst = (req.body or {}).get("analyst_id")
        if analyst not in self.store.analysts:
            raise HttpError(400, "unknown analyst")
        if a["status"] not in {"new", "assigned"}:
            raise HttpError(409, f"alert is {a['status']}")
        a["assigned_analyst_id"], a["status"] = analyst, "assigned"
        event = {
            "source": "bank.case-system",
            "detail-type": "alert.assigned",
            "detail": {
                "alert_id": alert_id,
                "alert_type": a["alert_type"],
                "business_line": a["business_line"],
                "assigned_analyst_id": analyst,
                "raised_at": a["raised_at"],
                "deadline_at": a["deadline_at"],
                "terrorism_financing": bool(a.get("terrorism_financing")),
            },
        }
        schemas.validate("intake-event", event)
        self.on_event(event)
        return Response(200, event)

    def save_package(self, req: Request, alert_id: str) -> Response:
        a = self._assigned(req, alert_id)
        if a["status"] in {"approved", "closed", "escalated"}:
            raise HttpError(409, f"alert is {a['status']}")
        pkg = req.body
        try:
            schemas.validate("case-package", pkg)
        except schemas.SchemaError as e:
            raise HttpError(400, str(e)) from e
        if pkg["alert_id"] != alert_id:
            raise HttpError(400, "package is for another alert")
        if pkg["draft"] is not None and pkg["draft_hash"] != sha256(pkg["draft"]):
            raise HttpError(400, "draft_hash doesn't match the draft")
        self.state.packages[alert_id] = pkg
        self.state.opened.pop(alert_id, None)  # a new package hasn't been read yet
        self.state.shadow[alert_id] = {k.lower(): v for k, v in req.headers.items()}.get("x-rollout-stage") == "shadow"
        if a["status"] == "assigned":
            a["status"] = "awaiting_analyst" if pkg["status"] != "manual" else "manual"
        return Response(204)

    def get_package(self, req: Request, alert_id: str) -> Response:
        self._reader(req, alert_id)
        pkg = self.state.packages.get(alert_id)
        if pkg is None:
            raise HttpError(404, "no package yet")
        if self.state.shadow.get(alert_id) and alert_id not in self.state.decisions:
            raise HttpError(403, "shadow: the agents' work shows only after your decision")
        if alert_id not in self.state.decisions:
            self.state.opened.setdefault(alert_id, now())  # reopening doesn't restart the clock
        return Response(200, pkg)

    def hold_token(self, req: Request, alert_id: str) -> Response:
        self._assigned(req, alert_id)
        token = (req.body or {}).get("task_token")
        if not token:
            raise HttpError(400, "task_token is required")
        self.state.tokens[alert_id] = token
        return Response(204)

    def add_note(self, req: Request, alert_id: str) -> Response:
        a = self._assigned(req, alert_id)
        text = str((req.body or {}).get("text", ""))[:2000]
        if not text:
            raise HttpError(400, "text is required")
        a["notes"].append(
            {"note_id": f"{alert_id}-N{len(a['notes']) + 1}", "author": req.analyst, "text": text, "created_at": now()}
        )
        return Response(201)

    def decide(self, req: Request, alert_id: str) -> Response:
        a = self._assigned(req, alert_id)
        body = req.body or {}
        decision, reason = body.get("decision"), str(body.get("reason", "")).strip()
        if decision not in {"approve", "close", "escalate", "reject"} or not reason:
            raise HttpError(400, "decision and reason are required")
        if alert_id in self.state.decisions or a["status"] not in DECIDABLE:
            raise HttpError(409, f"alert is {a['status']}")
        pkg = self.state.packages.get(alert_id)
        draft_hash = None
        if decision == "approve":
            if not pkg or pkg["draft"] is None:
                raise HttpError(409, "nothing to approve: work the alert manually")
            if body.get("draft_hash") != pkg["draft_hash"]:
                raise HttpError(409, "draft_hash doesn't match the draft on this alert")
            if pkg["draft"]["recommendation"]["outcome"] != "lodge":
                raise HttpError(409, "only a drafted SMR can be approved; close or escalate instead")
            draft_hash = pkg["draft_hash"]
        record = {
            "alert_id": alert_id,
            "decision": decision,
            "reason": reason,
            "analyst_id": req.analyst,
            "draft_hash": draft_hash,
            "opened_at": self.state.opened.get(alert_id),
            "decided_at": now(),
        }
        self.state.decisions[alert_id] = record
        a["status"] = {"approve": "approved", "close": "closed", "escalate": "escalated", "reject": "manual"}[decision]
        smr_ref = None
        if decision == "approve" and pkg:
            smr = build_smr(self.store, a, pkg, record)
            self.state.smrs[alert_id] = smr
            smr_ref = smr["report_reference"]
        if token := self.state.tokens.pop(alert_id, None):
            self.on_decision(token, record)
        return Response(200, {"alert_id": alert_id, "status": a["status"], "smr_reference": smr_ref})

    def close(self, req: Request, alert_id: str) -> Response:
        """Close alert: only after the assigned analyst decided to close it."""
        a = self._assigned(req, alert_id)
        d = self.state.decisions.get(alert_id)
        if not d or d["decision"] != "close" or d["analyst_id"] != a["assigned_analyst_id"]:
            raise HttpError(403, "only the assigned analyst can close an alert")
        a["status"] = "closed"
        return Response(200, {"alert_id": alert_id, "status": "closed"})

    def open_check(self, req: Request, alert_id: str) -> Response:
        """The workflow asks for a check on a decision already made. The decision, the status and any SMR stay as they
        are. Asking again returns the same check, so a replayed step opens nothing new."""
        self._assigned(req, alert_id)
        d = self.state.decisions.get(alert_id)
        if d is None:
            raise HttpError(409, "no decision to check yet")
        body = req.body or {}
        if "seconds_taken" not in body or not isinstance(body.get("seconds_needed"), int | float):
            raise HttpError(400, "seconds_taken and seconds_needed are required")
        check = self.state.checks.setdefault(
            alert_id,
            {k: d[k] for k in ("alert_id", "analyst_id", "decision", "opened_at", "decided_at")}
            | {
                "seconds_taken": body["seconds_taken"],
                "seconds_needed": body["seconds_needed"],
                "status": "open",
                "supervisor_id": None,
                "outcome": None,
                "note": None,
                "checked_at": None,
            },
        )
        return Response(200, check)

    def list_checks(self, req: Request) -> Response:
        if req.analyst not in SUPERVISORS:
            raise HttpError(403, "supervisors only")
        status = req.query.get("status")
        return Response(200, {"checks": [c for c in self.state.checks.values() if not status or c["status"] == status]})

    def finish_check(self, req: Request, alert_id: str) -> Response:
        """The supervisor's finding. It never changes the analyst's decision: a `follow_up` is for the supervisor to
        take up with the analyst under the bank's own process."""
        if req.analyst not in SUPERVISORS:
            raise HttpError(403, "supervisors only")
        check = self.state.checks.get(alert_id)
        if check is None:
            raise HttpError(404, f"no supervisor check on {alert_id}")
        if check["status"] != "open":
            raise HttpError(409, "this check is already done")
        body = req.body or {}
        outcome, note = body.get("outcome"), str(body.get("note", "")).strip()
        if outcome not in CHECK_OUTCOMES or not note:
            raise HttpError(400, "outcome (sound or follow_up) and note are required")
        check |= {
            "status": "done",
            "supervisor_id": req.analyst,
            "outcome": outcome,
            "note": note[:2000],
            "checked_at": now(),
        }
        return Response(200, check)

    def get_smr(self, req: Request, alert_id: str) -> Response:
        self._reader(req, alert_id)
        smr = self.state.smrs.get(alert_id)
        if smr is None:
            raise HttpError(404, "no SMR: only an approved alert has one")
        return Response(200, smr)


def build_smr(store: Store, alert: dict[str, Any], pkg: dict[str, Any], decision: dict[str, Any]) -> dict[str, Any]:
    """The SMR file for the analyst to upload. Built from the draft and the cited source records only."""
    draft = pkg["draft"]
    sections = draft["narrative"]

    def text(key: str) -> str:
        return " ".join(s["text"] for s in sections.get(key, []))

    cited = {fid for sec in sections.values() for s in sec for fid in s["finding_ids"]}
    sources = [f for fs in pkg["findings"] for f in fs["findings"] if f["id"] in cited]
    txn_ids = sorted({f["source"]["record_id"] for f in sources if f["source"]["record_id"].startswith("TXN-")})
    cus_ids = [alert["customer_id"]] + sorted(
        {f["source"]["record_id"] for f in sources if f["source"]["record_id"].startswith("CUS-")}
        - {alert["customer_id"]}
    )
    subjects = []
    for cid in cus_ids:
        c = store.customers[cid]
        subjects.append(
            {
                "customer_id": cid,
                "name": c["name"],
                "role": "account_holder" if cid == alert["customer_id"] else "linked_party",
                **({"date_of_birth": c["date_of_birth"]} if c["date_of_birth"] else {}),
                "address": c["address"],
                "occupation": c["occupation"],
                "accounts": ["****" + store.accounts[a]["account_number"][-4:] for a in c["account_ids"]],
            }
        )
    txns = []
    for tid in txn_ids:
        t = store.transactions[tid]
        row = {
            "transaction_id": tid,
            "date": t["date"],
            "amount": t["amount"],
            "currency": t["currency"],
            "type": t["type"] if t["type"] not in {"salary", "bill"} else "transfer_in",
        }
        if t["branch"]:
            row["branch"] = t["branch"]
        if t["counterparty"]:
            row["counterparty_country"] = t["counterparty"]["country"]
        txns.append(row)
    year = decision["decided_at"][:4]
    smr = {
        "schema": "smr.v1",
        "report_reference": f"SMR-{year}-{alert['alert_id'][4:]}",
        "reporting_entity": store.meta["reporting_entity"],
        "alert_id": alert["alert_id"],
        "suspicion_formed_on": decision["decided_at"][:10],
        "grounds": ["money_laundering"],
        "typology": pkg["plan"]["typology"] if pkg["plan"] else alert["alert_type"],
        "subjects": subjects,
        "grounds_for_suspicion": " ".join(x for x in [text("summary"), text("grounds_for_suspicion")] if x),
        "transactions": txns,
        "prepared_by": decision["analyst_id"],
        "approved_at": decision["decided_at"],
        "draft_hash": decision["draft_hash"],
    }
    if other := text("other_information"):
        smr["other_information"] = other
    schemas.validate("smr", smr)
    return smr
