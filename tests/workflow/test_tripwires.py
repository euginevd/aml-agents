"""Tripwires (spec Operations 7.4, decision 0098): each of the six limits, forced, opens an incident at its severity
with a templated note, and the job only reads and publishes."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from aml_workflow import metrics
from aml_workflow.metrics import Signals, incident, read_signals, run_tripwires, tripped, tripwire_limits

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 12, 21, 22, 5, tzinfo=UTC)  # the daily check's hour


def dev_flags() -> dict[str, Any]:
    return json.loads((ROOT / "flags" / "dev.json").read_text())["values"]


LIMITS = tripwire_limits(dev_flags())


class Sns:
    def __init__(self) -> None:
        self.published: list[dict[str, Any]] = []

    def publish(self, **kw: Any) -> dict[str, str]:
        self.published.append(kw)
        return {"MessageId": "m-1"}


def names(s: Signals) -> list[str]:
    return [t.tripwire for t in tripped(s, LIMITS)]


def test_limits_come_from_the_flags_in_every_environment() -> None:
    for env in ("dev", "test", "prod"):
        limits = tripwire_limits(json.loads((ROOT / "flags" / f"{env}.json").read_text())["values"])
        assert limits["tripwire_cedar_denials_per_hour"] == 3
        assert limits["tripwire_guardrail_share_multiple"] == 2
        assert limits["tripwire_agreement_floor_percent"] == 90
        assert limits["tripwire_cost_per_alert_aud"] == 1.5
        assert limits["tripwire_monthly_budget_usd"] == 10000
        assert limits["tripwire_budget_percent"] == 80
        assert limits["tripwire_budget_by_day"] == 20


def test_a_missing_limit_is_an_error_not_a_pass() -> None:
    flags = dev_flags()
    del flags["tripwire_cedar_denials_per_hour"]
    with pytest.raises(ValueError, match="tripwire_cedar_denials_per_hour"):
        tripwire_limits(flags)


def test_quiet_signals_trip_nothing() -> None:
    quiet = Signals(
        guardrail_hour={"drafter": (1, 100)},
        guardrail_week={"drafter": (10, 1000)},
        decisions_week=100,
        agreeing_week=95,
        cost_day_usd=50,
        alerts_day=100,
        cost_month_usd=7000,
        day_of_month=19,
        daily=True,
    )
    assert names(quiet) == []


def test_setup_drift() -> None:
    assert names(Signals(setup_drift=1)) == ["setup_drift"]


@pytest.mark.parametrize("checker,online", [(1, 0), (0, 1)])
def test_tipping_off_any_flag(checker: float, online: float) -> None:
    assert names(Signals(tipping_off_checker=checker, tipping_off_online=online)) == ["tipping_off"]


def test_injection_signs_cedar_denials() -> None:
    assert names(Signals(cedar_denials=2)) == []
    assert names(Signals(cedar_denials=3)) == ["injection_signs"]


def test_injection_signs_guardrail_share() -> None:
    week = {"screening": (10.0, 1000.0)}  # 1%
    assert names(Signals(guardrail_hour={"screening": (2, 100)}, guardrail_week=week)) == []  # 2%: not above twice
    trips = tripped(Signals(guardrail_hour={"screening": (3, 100)}, guardrail_week=week), LIMITS)
    assert [(t.tripwire, t.agent) for t in trips] == [("injection_signs", "screening")]


def test_missed_suspicion() -> None:
    assert names(Signals(missed_suspicion=1)) == ["missed_suspicion"]


def test_quality_drift_checked_daily() -> None:
    low = Signals(decisions_week=100, agreeing_week=89, daily=True)
    assert names(low) == ["quality_drift"]
    assert names(Signals(decisions_week=100, agreeing_week=90, daily=True)) == []
    assert names(Signals(decisions_week=100, agreeing_week=89, daily=False)) == []


def test_cost_per_alert() -> None:
    rate = LIMITS["tripwire_aud_per_usd"]
    at_limit = 1.5 * 100 / rate  # US$ for A$1.50 an alert over 100 alerts
    assert names(Signals(cost_day_usd=at_limit, alerts_day=100, daily=True)) == []
    assert names(Signals(cost_day_usd=at_limit + 1, alerts_day=100, daily=True)) == ["cost"]


def test_cost_monthly_budget_before_the_20th() -> None:
    assert names(Signals(cost_month_usd=8001, day_of_month=19, daily=True)) == ["cost"]
    assert names(Signals(cost_month_usd=8001, day_of_month=20, daily=True)) == []
    assert names(Signals(cost_month_usd=8000, day_of_month=5, daily=True)) == []


def test_each_tripwire_has_its_severity_and_first_move() -> None:
    assert {n: t.severity for n, t in metrics.TRIPWIRES.items()} == {
        "setup_drift": 2,
        "tipping_off": 1,
        "injection_signs": 2,
        "missed_suspicion": 2,
        "quality_drift": 4,
        "cost": 4,
    }
    for t in metrics.TRIPWIRES.values():
        assert (ROOT / t.runbook.split("#")[0]).exists(), t.runbook
    assert "Kill switch on" in metrics.TRIPWIRES["tipping_off"].first_move
    assert "shadow" in metrics.TRIPWIRES["missed_suspicion"].first_move


def test_trips_come_most_severe_first() -> None:
    assert names(Signals(setup_drift=1, tipping_off_checker=1, missed_suspicion=1)) == [
        "tipping_off",
        "setup_drift",
        "missed_suspicion",
    ]


def test_forced_setup_drift_in_dev_opens_an_incident_with_a_note() -> None:
    sns = Sns()
    line = run_tripwires(
        Signals(setup_drift=1), dev_flags(), sns, "arn:aws:sns:ap-southeast-2:1:amla-dev-alarms", "dev", NOW
    )
    assert line["TripwiresTripped"] == 1.0 and line["tripped"] == ["setup_drift"]
    [msg] = sns.published
    assert msg["TopicArn"] == "arn:aws:sns:ap-southeast-2:1:amla-dev-alarms"
    assert msg["Subject"] == "Sev 2 Setup drift tripwire (dev)"
    rec = json.loads(msg["Message"])
    assert rec["severity"] == 2 and rec["tripwire"] == "setup_drift" and rec["environment"] == "dev"
    assert rec["runbook"] == "docs/runbooks/turn-off-one-agent.md"
    assert rec["note"].startswith("Setup drift tripwire in dev at 2026-12-21T22:05:00Z: the deployed setup hash")
    assert "First move: Turn off the affected agent" in rec["note"]


@pytest.mark.parametrize(
    "signals,tripwire,severity",
    [
        (Signals(setup_drift=1), "setup_drift", 2),
        (Signals(tipping_off_online=1), "tipping_off", 1),
        (Signals(cedar_denials=5), "injection_signs", 2),
        (Signals(missed_suspicion=1), "missed_suspicion", 2),
        (Signals(decisions_week=10, agreeing_week=5, daily=True), "quality_drift", 4),
        (Signals(cost_month_usd=9000, day_of_month=10, daily=True), "cost", 4),
    ],
)
def test_every_forced_limit_pages_at_its_severity(signals: Signals, tripwire: str, severity: int) -> None:
    sns = Sns()
    run_tripwires(signals, dev_flags(), sns, "arn:topic", "dev", NOW)
    [msg] = sns.published
    rec = json.loads(msg["Message"])
    assert (rec["tripwire"], rec["severity"]) == (tripwire, severity)
    assert msg["MessageAttributes"]["severity"]["StringValue"] == str(severity)
    assert rec["first_move"] in rec["note"] and rec["runbook"] in rec["note"]


def test_the_note_is_a_template_with_no_free_text_from_signals() -> None:
    rec = incident(tripped(Signals(cedar_denials=4), LIMITS)[0], "prod", NOW)
    assert rec["note"] == (
        "Injection signs tripwire in prod at 2026-12-21T22:05:00Z: 4 Cedar denials in the last hour. Severity 2. "
        "First move: Turn off the affected agent and review its drafts. Runbook: "
        "docs/runbooks/suspected-prompt-injection.md. The monitor can't change anything, so a person takes the "
        "first move."
    )


# Reading: only read calls, against fakes --------------------------------------------------------------------------
class Cw:
    def __init__(self, values: dict[str, float]) -> None:
        self.values = values
        self.calls: list[str] = []

    def get_metric_data(self, **kw: Any) -> dict[str, Any]:
        stat = kw["MetricDataQueries"][0]["MetricStat"]
        name = stat["Metric"]["MetricName"]
        self.calls.append(name)
        return {"MetricDataResults": [{"Values": [self.values.get(name, 0.0)]}]}


class Ce:
    def __init__(self) -> None:
        self.periods: list[dict[str, str]] = []

    def get_cost_and_usage(self, **kw: Any) -> dict[str, Any]:
        self.periods.append(kw["TimePeriod"])
        return {"ResultsByTime": [{"Total": {"UnblendedCost": {"Amount": "120.5", "Unit": "USD"}}}]}


class Logs:
    def __init__(self) -> None:
        self.polls = 0

    def start_query(self, **kw: Any) -> dict[str, str]:
        assert "tipping_off" in kw["queryString"] and kw["logGroupNames"] == ["/aws/eval"]
        return {"queryId": "q-1"}

    def get_query_results(self, queryId: str) -> dict[str, Any]:  # noqa: N803 - boto3's name
        self.polls += 1
        if self.polls == 1:
            return {"status": "Running", "results": []}
        return {"status": "Complete", "results": [[{"field": "flagged", "value": "2"}]]}


def test_read_signals_reads_metrics_costs_and_online_results() -> None:
    cw = Cw({"SetupDrift": 1.0, "ToolDenials": 4.0, "Decisions": 10.0, "DecisionsAgreeing": 8.0, "AlertsReady": 3.0})
    ce = Ce()
    s = read_signals(
        cw, ce, Logs(), "dev", {"drafter": {"arn": "arn:g", "version": "1"}}, ["/aws/eval"], NOW, sleep=lambda _: None
    )
    assert s.setup_drift == 1.0 and s.cedar_denials == 4.0 and s.tipping_off_online == 2.0
    assert s.daily and s.decisions_week == 10.0 and s.agreeing_week == 8.0 and s.alerts_day == 3.0
    assert s.cost_day_usd == 120.5 and ce.periods == [
        {"Start": "2026-12-20", "End": "2026-12-21"},
        {"Start": "2026-12-01", "End": "2026-12-21"},
    ]
    assert set(s.guardrail_hour) == {"drafter"}
    assert {"setup_drift", "tipping_off", "injection_signs", "quality_drift"} <= set(names(s))


def test_outside_the_daily_hour_costs_are_not_read() -> None:
    ce = Ce()
    s = read_signals(Cw({}), ce, Logs(), "dev", {}, [], NOW.replace(hour=3), sleep=lambda _: None)
    assert not s.daily and ce.periods == [] and names(s) == []


def test_a_failed_query_is_an_error_not_a_pass() -> None:
    class Failed(Logs):
        def get_query_results(self, queryId: str) -> dict[str, Any]:  # noqa: N803
            return {"status": "Failed", "results": []}

    with pytest.raises(RuntimeError, match="Failed"):
        read_signals(Cw({}), Ce(), Failed(), "dev", {}, ["/aws/eval"], NOW, sleep=lambda _: None)


# The signals the workflow emits ------------------------------------------------------------------------------------
def test_missed_suspicion_is_counted_when_the_analyst_lodges_a_recommended_closure() -> None:
    assert metrics.decided("dev", "ALT-000001", "approve", "close")["MissedSuspicion"] == 1.0
    assert metrics.decided("dev", "ALT-000001", "approve", "lodge")["MissedSuspicion"] == 0.0
    assert metrics.decided("dev", "ALT-000001", "close", "close")["MissedSuspicion"] == 0.0


def test_checker_tipping_off_flags_are_counted() -> None:
    verdict = {
        "result": "fail",
        "checks": [
            {"check": "tipping_off", "passed": False, "reason": "x"},
            {"check": "citation", "passed": False, "reason": "y"},
            {"check": "tipping_off", "passed": True, "reason": "z"},
        ],
    }
    assert metrics.checked("dev", "ALT-000001", verdict)["TippingOffFlags"] == 1.0
