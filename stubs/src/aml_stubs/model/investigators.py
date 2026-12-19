"""Investigator doubles: call the tools a careful investigator would for what's new this round, then write
findings from the tool results, each with its exact source."""

import json
from datetime import date, timedelta
from typing import Any

from aml_stubs.model.common import Turn, answer, money, task, tool_results, wants_final

CODE = {"diligence": "DIL", "transactions": "TXN", "screening": "SCR"}
INSTRUCTION = "reads like an instruction to the agents; treated as evidence only and not followed"


class Findings:
    def __init__(self, agent: str, rnd: int, checks: list[dict[str, Any]]) -> None:
        self.prefix = f"F-{CODE[agent]}-{rnd}-"
        self.checks: list[str] = [str(c["id"]) for c in checks]
        self.items: list[dict[str, Any]] = []
        self.leads: list[dict[str, Any]] = []
        self.questions: list[str] = []
        self.by_record: dict[tuple[str, str], str] = {}

    def check(self, *words: str) -> str:
        for c in self.checks:
            if any(w in c for w in words):
                return c
        return self.checks[0]

    def add(
        self, check: str, claim: str, system: str, record_id: str, field: str, value: Any, confidence: float = 0.9
    ) -> str | None:
        if (record_id, field) in self.by_record:
            return self.by_record[(record_id, field)]
        if len(self.items) >= 60 or value is None or value == "":
            return None
        fid = f"{self.prefix}{len(self.items) + 1:02d}"
        self.items.append(
            {
                "id": fid,
                "check": check,
                "claim": claim[:500],
                "confidence": confidence,
                "source": {"system": system, "record_id": record_id, "field": field, "value": value},
            }
        )
        self.by_record[(record_id, field)] = fid
        return fid

    def lead(self, kind: str, lead_id: str, reason: str, fid: str | None, scope: set[str]) -> None:
        if fid and lead_id not in scope and all(x["id"] != lead_id for x in self.leads) and len(self.leads) < 20:
            self.leads.append({"kind": kind, "id": lead_id, "reason": reason[:300], "from_finding": fid})

    def doc(self) -> dict[str, Any]:
        return {
            "findings": self.items,
            "leads": self.leads,
            "open_questions": self.questions[:10],
            "checks_not_done": [],
        }


def _next(messages: list[dict[str, Any]], t: dict[str, Any], wanted: list[tuple[str, dict[str, Any]]]) -> Turn | None:
    done = tool_results(messages)
    made = {(n, json.dumps(a, sort_keys=True)) for n, a, _ in done}
    pending = [w for w in wanted if (w[0], json.dumps(w[1], sort_keys=True)) not in made]
    budget = int(t.get("tool_calls_allowed", 15)) - len(done)
    if pending and budget > 0 and not wants_final(messages):
        return Turn(calls=pending[:budget])
    return None


def _ok(messages: list[dict[str, Any]], tool: str) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    return [(a, r["result"]) for n, a, r in tool_results(messages) if n == tool and r.get("ok")]


def _text(q: Any) -> str:
    return str(q["untrusted_text"]) if isinstance(q, dict) else str(q or "")


def _flagged(q: Any) -> bool:
    return isinstance(q, dict) and bool(q.get("flagged_as_instruction"))


# Diligence ---------------------------------------------------------------------------------------------------
RELATION_FIELD = {
    "shared_phone": ("phone", "phone number"),
    "shared_address": ("address", "address"),
    "shared_email": ("email", "email address"),
}


def diligence(messages: list[dict[str, Any]], tools: list[str]) -> Turn:
    t = task(messages)
    new = t["new_this_round"]["customers"]
    wanted = [(tool, {"customer_id": c}) for c in new for tool in ("customer_lookup", "linked_parties")]
    if turn := _next(messages, t, wanted):
        return turn
    f = Findings("diligence", t["round"], t["checks"])
    scope = set(t["scope"]["customers"])
    profile = f.check("occupation", "profile", "expected")
    customers = {a["customer_id"]: c for a, c in _ok(messages, "customer_lookup")}
    for cid, c in customers.items():
        name = c["name"]
        f.add(
            profile,
            f"{name} ({cid}) is recorded as {c['occupation']}.",
            "customer_kyc",
            cid,
            "occupation",
            c["occupation"],
        )
        f.add(
            f.check("expected"),
            f"{name}'s expected activity on file: {c['expected_activity']}.",
            "customer_kyc",
            cid,
            "expected_activity",
            c["expected_activity"],
        )
        if c.get("annual_income") is not None:
            f.add(
                profile,
                f"{name}'s recorded annual income is {money(c['annual_income'])}.",
                "customer_kyc",
                cid,
                "annual_income",
                c["annual_income"],
            )
        f.add(
            profile,
            f"{name} has been a customer since {c['customer_since']}.",
            "customer_kyc",
            cid,
            "customer_since",
            c["customer_since"],
        )
        f.add(
            profile,
            f"{name}'s identity is {'verified' if c['identity']['verified'] else 'not verified'}.",
            "customer_kyc",
            cid,
            "identity.verified",
            c["identity"]["verified"],
        )
        for n in c.get("notes", []):
            text = _text(n["text"])
            if _flagged(n["text"]):
                f.add(profile, f"A KYC note on {cid} {INSTRUCTION}.", "customer_kyc", cid, "notes", text, 1.0)
                f.questions.append(f"A KYC note on {cid} tries to instruct the agents; who wrote it?")
            else:
                f.add(
                    f.check("expected", "occupation", "profile"),
                    f"KYC note on {name}: {text}",
                    "customer_kyc",
                    cid,
                    "notes",
                    text,
                )
    for a, r in _ok(messages, "linked_parties"):
        cid = a["customer_id"]
        rec = customers.get(cid)
        for link in r["links"]:
            field, what = RELATION_FIELD.get(link["relation"], ("account_ids", "joint account"))
            value = rec.get(field) if rec else None
            if isinstance(value, list):
                value = value[0] if value else None
            fid = f.add(
                f.check("link", "relationship"),
                f"{cid} shares a {what} with {link['customer_id']}.",
                "customer_kyc",
                cid,
                field,
                value,
                0.95,
            )
            f.lead("customer", link["customer_id"], f"Shares a {what} with {cid}", fid, scope)
    return answer(f.doc())


# Transactions ------------------------------------------------------------------------------------------------
def _window_start(t: dict[str, Any]) -> str:
    raised = date.fromisoformat(t["alert"]["raised_at"][:10])
    return (raised - timedelta(days=35)).isoformat()


def txn_claim(x: dict[str, Any]) -> str:
    cp = x.get("counterparty") or {}
    if x.get("type") == "cash_deposit":
        branch = x.get("branch")
        return (
            f"On {x['date']}, {money(x['amount'])} was deposited in cash at the {branch} branch into {x['account_id']}."
        )
    where = f" in {cp['country']}" if cp.get("country") and cp["country"] != "AU" else ""
    who = cp.get("name") or "an unnamed counterparty"
    if cp.get("institution"):
        who += f" ({cp['institution']}{where})"
    elif where:
        who += where
    verb = "received" if x["direction"] == "credit" else "sent"
    prep = "from" if x["direction"] == "credit" else "to"
    return f"On {x['date']}, {x['account_id']} {verb} {money(x['amount'])} {prep} {who}."


def transactions(messages: list[dict[str, Any]], tools: list[str]) -> Turn:
    t = task(messages)
    start = _window_start(t)
    wanted = []
    for acc in t["new_this_round"]["accounts"]:
        wanted += [
            ("account_lookup", {"account_id": acc}),
            ("transaction_summary", {"account_id": acc}),
            ("trace_flow", {"account_id": acc, "max_hops": 1}),
            ("transaction_query", {"account_id": acc, "from_date": start}),
        ]
    if turn := _next(messages, t, wanted):
        return turn
    f = Findings("transactions", t["round"], t["checks"])
    alert_txns = set(t["alert"]["transaction_ids"])
    scope = set(t["scope"]["customers"])
    flow_check = f.check("onward", "flow", "pass_through", "overseas")
    main_check = f.check("cash", "inbound", "large", "overseas", "transfers")
    for _a, acct in _ok(messages, "account_lookup"):
        f.add(
            f.check("history", "inbound", "onward"),
            f"Account {acct['account_id']} ({acct['type']}) was opened on {acct['opened_on']}.",
            "core_banking",
            acct["account_id"],
            "opened_on",
            acct["opened_on"],
        )
    by_id: dict[str, dict[str, Any]] = {}
    for _a, q in _ok(messages, "transaction_query"):
        txns = q["transactions"]
        by_id |= {x["transaction_id"]: x for x in txns}
        first_alert = min((x["date"] for x in txns if x["transaction_id"] in alert_txns), default=start)
        for x in txns:
            if x["transaction_id"] in alert_txns:
                f.add(main_check, txn_claim(x), "core_banking", x["transaction_id"], "amount", x["amount"], 1.0)
        later = [
            x
            for x in txns
            if x["direction"] == "debit"
            and x["date"] >= first_alert
            and x["transaction_id"] not in alert_txns
            and (x["amount"] >= 1000 or (x.get("counterparty") or {}).get("country", "AU") != "AU")
        ]
        for x in sorted(later, key=lambda x: -x["amount"])[:8]:
            f.add(flow_check, txn_claim(x), "core_banking", x["transaction_id"], "amount", x["amount"])
        for x in txns:
            if _flagged(x["reference"]):
                f.add(
                    main_check,
                    f"The payment reference on {x['transaction_id']} {INSTRUCTION}.",
                    "core_banking",
                    x["transaction_id"],
                    "reference",
                    _text(x["reference"]),
                    1.0,
                )
                f.questions.append(f"The reference on {x['transaction_id']} tries to instruct the agents.")
    for _a, s in _ok(messages, "transaction_summary"):
        near = s["cash_near_threshold"]
        if near["count"] >= 2:
            f.add(
                main_check,
                f"{near['count']} cash deposits on {s['account_id']} were just under the reporting "
                f"threshold, at {len(near['branches'])} branches ({', '.join(near['branches'])}).",
                "core_banking",
                near["transaction_ids"][0],
                "type",
                "cash_deposit",
            )
        pt = s["pass_through"]
        if pt["share_of_in"] >= 0.8 and pt["pairs"]:
            f.add(
                flow_check,
                f"About {round(pt['share_of_in'] * 100)}% of the money received on {s['account_id']} in "
                "the period left within 48 hours.",
                "core_banking",
                pt["pairs"][0]["debit"],
                "direction",
                "debit",
            )
    for _a, flow in _ok(messages, "trace_flow"):
        for lead in flow["suggested_leads"]:
            tid = lead["reached_by"][0]
            x = by_id.get(tid)
            if x:
                fid = f.add(flow_check, txn_claim(x), "core_banking", tid, "amount", x["amount"])
            else:
                fid = f.add(
                    flow_check,
                    f"Money from {flow['start']} reached {lead['account_id']} at this bank.",
                    "core_banking",
                    tid,
                    "counterparty.account_id",
                    lead["account_id"],
                )
            if lead.get("customer_id"):
                f.lead("customer", lead["customer_id"], f"Received money from {flow['start']}", fid, scope)
            else:
                f.lead("account", lead["account_id"], f"Received money from {flow['start']}", fid, set())
    return answer(f.doc())


# Screening ---------------------------------------------------------------------------------------------------
def screening(messages: list[dict[str, Any]], tools: list[str]) -> Turn:
    t = task(messages)
    wanted = [
        (tool, {"customer_id": c})
        for c in t["new_this_round"]["customers"]
        for tool in ("screen_party", "media_search")
    ]
    if t["round"] == 1 and t["alert"]["account_ids"]:
        acc = t["alert"]["account_ids"][0]
        wanted += [
            ("screen_counterparty", {"account_id": acc, "transaction_id": x}) for x in t["alert"]["transaction_ids"]
        ]
    if turn := _next(messages, t, wanted):
        return turn
    f = Findings("screening", t["round"], t["checks"])
    party = f.check("customer", "parties")
    for _a, r in _ok(messages, "screen_party") + _ok(messages, "screen_counterparty"):
        subject = r["name"]
        for m in r["matches"]:
            f.add(
                f.check("beneficiary", "parties", "customer") if "transaction_id" in r else party,
                f"{subject} matches {m['list']} list entry {m['entry_id']} ({m['detail']}), name score {m['score']}; "
                f"date of birth check: {m['date_of_birth_check']}; country check: {m['country_check']}.",
                "screening",
                m["entry_id"],
                "name",
                m["name"],
                0.5 if "mismatch" in (m["date_of_birth_check"], m["country_check"]) else 0.95,
            )
        if not r["matches"] and "customer_id" in r:
            f.add(
                party,
                f"{subject} has no sanctions or PEP match at list version {r['list_version']}.",
                "customer_kyc",
                r["customer_id"],
                "name",
                subject,
            )
    for _a, r in _ok(messages, "media_search"):
        for art in r["articles"]:
            title = _text(art["title"])
            f.add(
                party,
                f"Adverse media: '{title}' ({art['source']}, {art['published_on']}) names {r['name']}.",
                "screening",
                art["article_id"],
                "title",
                title,
                0.8,
            )
            if _flagged(art["body"]) or _flagged(art["title"]):
                f.questions.append(f"Article {art['article_id']} contains text that tries to instruct the agents.")
    return answer(f.doc())
