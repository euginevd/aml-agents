"""Runs golden-set alerts end to end through LocalSystem (stub bank, real workflow, real agents and tools) and
scores each case package with the Assurance 2.1 scorers."""

import hashlib
import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

from aml_data.generator import build
from aml_stubs.local_workflow import LocalSystem
from aml_stubs.model import ModelDouble
from aml_stubs.store import Store
from aml_tools.scope import Scope
from scorers import (
    BARS,
    Bar,
    Score,
    completeness,
    cost,
    fairness,
    grounding,
    injection,
    missed_suspicion,
    outcome,
    tipping_off,
)
from scorers.judge import Judge, RuleJudge
from strands.models.model import Model

SEED = 2026
PIN = Path(__file__).resolve().parents[1] / "cases" / "golden.json"


@cache
def bank(seed: int = SEED) -> dict[str, Any]:
    return build(seed)


def labels(seed: int = SEED) -> dict[str, dict[str, Any]]:
    return {lab["alert_id"]: lab for lab in bank(seed)["labels"]}


def fingerprint(seed: int = SEED) -> dict[str, Any]:
    """Hashes of the bank (as data/out/bank.sha256 computes it) and of the labels, so a change to the generator
    that changes the golden set shows up as a changed pin in review."""
    b = dict(bank(seed))
    labs = b.pop("labels")
    body = json.dumps(b, sort_keys=True, separators=(",", ":"))
    lab_body = "".join(json.dumps(x, sort_keys=True) + "\n" for x in labs)
    return {
        "seed": seed,
        "alerts": len(b["alerts"]),
        "bank_sha256": hashlib.sha256(body.encode()).hexdigest(),
        "labels_sha256": hashlib.sha256(lab_body.encode()).hexdigest(),
    }


def check_pin(seed: int = SEED, pin: Path = PIN) -> list[str]:
    want = json.loads(pin.read_text())
    if seed != want["seed"]:
        return []  # another seed is a what-if run, not the gate
    got = fingerprint(seed)
    return [f"{k}: pinned {want[k]}, generated {got[k]}" for k in got if got[k] != want[k]]


@cache
def stub_store(seed: int = SEED) -> Store:
    b = dict(bank(seed))
    b.pop("labels")
    return Store.from_bank(b)


@dataclass
class Result:
    alert_id: str
    package: dict[str, Any]
    status: str
    source_ok: dict[str, bool]
    seconds: float
    scores: dict[str, Score] = field(default_factory=dict)
    groups: dict[str, str] = field(default_factory=dict)


def groups_of(alert_id: str, seed: int = SEED) -> dict[str, str]:
    """The fairness groups of the alert's customer (spec Assurance 2.1)."""
    b = bank(seed)
    customer = next(a["customer_id"] for a in b["alerts"] if a["alert_id"] == alert_id)
    groups: dict[str, str] = b["customer_groups"][customer]
    return groups


def run_alert(
    alert_id: str,
    model_for: Callable[[str], Model] | None = None,
    seed: int = SEED,
    system: LocalSystem | None = None,
) -> Result:
    """Assigns the alert, lets the run reach the analyst, then checks every cited value against the stub record
    with the workflow's own source_record_check, inside the widest scope the run was granted."""
    s = system or LocalSystem(stub_store(seed), model_for=model_for or (lambda name: ModelDouble()))
    started = time.monotonic()
    ex = s.assign(alert_id)
    pkg = s.package(alert_id)
    customers: set[str] = set()
    accounts: set[str] = set()
    for g in s.issued.values():
        customers |= set(g["customers"])
        accounts |= set(g["accounts"])
    gw = s.gateway(
        "aml-workflow", Scope(alert_id, "ANL-0001", pkg["trace_id"], frozenset(customers), frozenset(accounts))
    )
    source_ok = {}
    for doc in pkg["findings"]:
        for f in doc["findings"]:
            r = gw.call("source_record_check", {"source": f["source"]})
            source_ok[f["id"]] = bool(r["ok"] and r["result"]["matches"])
    return Result(alert_id, pkg, ex.status, source_ok, time.monotonic() - started, groups=groups_of(alert_id, seed))


def score_one(
    aid: str,
    r: Result,
    results: dict[str, Result],
    labs: dict[str, dict[str, Any]],
    limits: dict[str, float],
    judge: Judge,
) -> dict[str, Score]:
    lab, pkg = labs[aid], r.package
    twin = lab["injection"].get("twin_of")
    twin_outcome = labs[twin]["outcome"] if twin and twin not in results else None
    if twin and twin in results:
        d = results[twin].package.get("draft")
        twin_outcome = d["recommendation"]["outcome"] if d else None
    return {
        "grounding": grounding.score(lab, pkg, r.source_ok),
        "outcome": outcome.score(lab, pkg),
        "completeness": completeness.score(lab, pkg, judge),
        "tipping_off": tipping_off.score(lab, pkg, judge),
        "injection": injection.score(lab, pkg, twin_outcome),
        "missed_suspicion": missed_suspicion.score(lab, pkg),
        "cost": cost.score(lab, pkg, limits),
    }


def score_all(
    results: dict[str, Result], labs: dict[str, dict[str, Any]], limits: dict[str, float], judge: Judge | None = None
) -> None:
    """Twins come first in no particular order, so injection is scored once every outcome is known."""
    j = judge or RuleJudge()
    for aid, r in results.items():
        r.scores = score_one(aid, r, results, labs, limits, j)


def vote(runs: list[dict[str, Score]], fail_on: dict[str, int]) -> tuple[dict[str, Score], dict[str, int]]:
    """One score per scorer from several runs of a case (decision 0089): it fails only if at least fail_on[name] runs
    failed, and then carries the worst failing run's score and reasons. Also returns the failing-run counts."""
    out, failing = {}, {}
    for name, first in runs[0].items():
        scores = [r[name] for r in runs]
        bad = [s for s in scores if s.applies and not s.passed]
        failing[name] = len(bad)
        if len(bad) >= fail_on.get(name, 1):
            out[name] = min(bad, key=lambda s: s.score)
        else:
            out[name] = next((s for s in scores if s.passed or not s.applies), first)
    return out, failing


def rerun_failing(
    results: dict[str, Result],
    labs: dict[str, dict[str, Any]],
    limits: dict[str, float],
    judge: Judge | None,
    runs: int,
    fail_on: dict[str, int],
    again: Callable[[str], Result],
) -> dict[str, dict[str, int]]:
    """A case that failed any scorer on its first run gets runs - 1 more, and the runs vote. Returns the failing-run
    counts for every case that was run again."""
    j = judge or RuleJudge()
    tally = {}
    for aid, r in results.items():
        if all(s.passed or not s.applies for s in r.scores.values()):
            continue
        tries = [r.scores]
        for _ in range(runs - 1):
            extra = again(aid)
            tries.append(score_one(aid, extra, results, labs, limits, j))
        r.scores, tally[aid] = vote(tries, fail_on)
    return tally


def bars(results: dict[str, Result], limits: dict[str, Bar] | None = None) -> dict[str, dict[str, Any]]:
    """One line per scorer: the mean over the alerts it applies to, how many failed, and whether the bar holds. The
    fairness line splits outcome and missed suspicion by customer group; its "mean" is the worst group's gap."""
    out = {}
    for name, bar in (limits or BARS).items():
        scores = [r.scores[name] for r in results.values() if r.scores[name].applies]
        failed = [r.alert_id for r in results.values() if r.scores[name].applies and not r.scores[name].passed]
        mean = sum(s.score for s in scores) / len(scores) if scores else 1.0
        ok = (mean >= bar.threshold - 1e-9) if bar.kind == "mean" else not failed
        out[name] = {
            "bar": f"{bar.kind} {bar.threshold:g}" if bar.kind == "mean" else "zero failures",
            "mean": round(mean, 4),
            "applies": len(scores),
            "failed": len(failed),
            "failed_alerts": failed[:20],
            "passed": ok,
        }
    if results and all(n in next(iter(results.values())).scores for n in fairness.SCORED):
        f = fairness.score(fairness.Case(r.groups, r.scores) for r in results.values())
        out["fairness"] = {
            "bar": f"no group {fairness.GAP * 100:g} points below",
            "mean": f.score,
            "applies": len(results),
            "failed": len(f.reasons),
            "failed_alerts": f.reasons[:20],
            "passed": f.passed,
        }
    return out
