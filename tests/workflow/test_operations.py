"""What operations watch: run metrics in embedded metric format, the SMR deadline watch, and the kill switch."""

import io
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from aml_stubs.local_workflow import LocalSystem
from aml_workflow import deadline, metrics
from conftest import scenario_alert, store

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "flags"))
import kill_switch  # noqa: E402


def test_package_and_decision_emit_metrics() -> None:
    s = LocalSystem(store())
    a = scenario_alert("structuring_tp")
    s.assign(a["alert_id"])
    saved = [m for m in s.metrics if m["event"] == "package_saved"]
    assert len(saved) == 1 and saved[0]["AlertsReady"] == 1.0 and saved[0]["TokenCapHits"] == 0.0
    assert {d["Name"] for d in saved[0]["_aws"]["CloudWatchMetrics"][0]["Metrics"]} >= {
        "SecondsToAnalyst",
        "TokensPerAlert",
    }
    s.decide(a["alert_id"], "approve")
    decided = [m for m in s.metrics if m["event"] == "decision"]
    assert decided[0]["DecisionsAgreeing"] == 1.0 and decided[0]["recommended"] == "lodge"


def test_disagreement_counts() -> None:
    line = metrics.decided("dev", "ALT-000001", "close", "lodge")
    assert line["Decisions"] == 1.0 and line["DecisionsAgreeing"] == 0.0
    assert metrics.decided("dev", "ALT-000001", "close", None)["DecisionsAgreeing"] == 0.0


def test_manual_package_counts_as_not_ready() -> None:
    s = LocalSystem(store(), flag_overrides={"agents_enabled": False})
    s.assign(scenario_alert("mule_tp")["alert_id"])
    saved = [m for m in s.metrics if m["event"] == "package_saved"]
    assert saved[0]["AlertsNotReady"] == 1.0 and saved[0]["status"] == "manual"


def test_business_days_skip_weekends() -> None:
    fri = datetime(2026, 12, 18, 12, tzinfo=UTC)  # a Friday
    assert deadline.business_days_left(fri, datetime(2026, 12, 21, 12, tzinfo=UTC)) == 1.0
    assert deadline.business_days_left(fri, datetime(2026, 12, 22, 12, tzinfo=UTC)) == 2.0
    assert deadline.business_days_left(fri, datetime(2026, 12, 18, 6, tzinfo=UTC)) == -0.25


class Sfn:
    def __init__(self, deadlines: list[str], raised: list[str] | None = None, tf: list[bool] | None = None) -> None:
        raised = raised or ["2026-12-15T09:00:00Z"] * len(deadlines)
        tf = tf or [False] * len(deadlines)
        self.inputs = {
            f"arn:ex:{i}": {
                "detail": {"alert_id": f"ALT-00000{i}", "raised_at": r, "deadline_at": d, "terrorism_financing": t}
            }
            for i, (d, r, t) in enumerate(zip(deadlines, raised, tf, strict=True))
        }

    def get_paginator(self, name: str) -> Any:
        outer = self

        class P:
            def paginate(self, **kw: Any) -> list[dict[str, Any]]:
                assert kw["statusFilter"] == "RUNNING"
                return [{"executions": [{"executionArn": a} for a in outer.inputs]}]

        return P()

    def describe_execution(self, executionArn: str) -> dict[str, Any]:  # noqa: N803 - boto3's name
        return {"input": json.dumps(self.inputs[executionArn])}


def test_deadline_watch_counts_alerts_within_a_business_day() -> None:
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    sfn = Sfn(["2026-12-21T09:00:00Z", "2026-12-30T09:00:00Z", "2026-12-17T09:00:00Z"])
    line = deadline.check(sfn, "arn:sm", now, "dev")
    assert line["AlertsNearDeadline"] == 2.0 and line["RunsWaiting"] == 3.0
    assert {a["alert_id"] for a in line["alerts"]} == {"ALT-000000", "ALT-000002"}


def test_terrorism_financing_alert_escalates_with_half_its_24_hours_left() -> None:
    """A 24-hour deadline (AUSTRAC, terrorism financing) escalates at 12 hours left, not a business day out."""
    raised, due = "2026-12-21T09:00:00Z", "2026-12-22T09:00:00Z"  # Monday to Tuesday
    for hour, near in [(9, False), (20, False), (21, True), (23, True)]:
        now = datetime(2026, 12, 21, hour, tzinfo=UTC)
        line = deadline.check(Sfn([due], [raised]), "arn:sm", now, "dev")
        assert line["AlertsNearDeadline"] == float(near), hour
        if near:
            assert line["alerts"][0]["urgency"] == "24_hours" and line["alerts"][0]["hours_left"] <= 12


def test_urgent_alert_over_a_weekend_runs_on_clock_hours() -> None:
    """Business days don't stretch the 24-hour clock: raised Friday night, it escalates on Saturday morning."""
    now = datetime(2026, 12, 19, 10, tzinfo=UTC)  # Saturday
    line = deadline.check(Sfn(["2026-12-19T21:00:00Z"], ["2026-12-18T21:00:00Z"]), "arn:sm", now, "dev")
    assert line["AlertsNearDeadline"] == 1.0


def test_three_day_alert_still_warns_a_business_day_out() -> None:
    raised, due = "2026-12-14T09:00:00Z", "2026-12-17T09:00:00Z"  # Monday to Thursday
    early = deadline.check(Sfn([due], [raised]), "arn:sm", datetime(2026, 12, 15, 9, tzinfo=UTC), "dev")
    late = deadline.check(Sfn([due], [raised]), "arn:sm", datetime(2026, 12, 16, 10, tzinfo=UTC), "dev")
    assert early["AlertsNearDeadline"] == 0.0
    assert late["AlertsNearDeadline"] == 1.0 and late["alerts"][0]["urgency"] == "3_business_days"


def test_urgency_comes_from_the_deadline_window() -> None:
    assert deadline.urgency({"raised_at": "2026-12-21T09:00:00Z", "deadline_at": "2026-12-22T09:00:00Z"}) == "24_hours"
    assert deadline.urgency({"raised_at": "2026-12-21T09:00:00Z", "deadline_at": "2026-12-24T09:00:00Z"}) == (
        "3_business_days"
    )
    assert deadline.urgency({"deadline_at": "2026-12-24T09:00:00Z"}) == "24_hours"


def test_flagged_alert_is_on_the_24_hour_clock_even_with_a_longer_deadline() -> None:
    """A case system that flags terrorism financing but sets 3 business days is still watched on 24 hours. The
    watch brings the due time forward for its own alarm; it never writes a deadline back."""
    raised, due = "2026-12-21T09:00:00Z", "2026-12-24T09:00:00Z"
    detail = {"raised_at": raised, "deadline_at": due, "terrorism_financing": True}
    assert deadline.urgency(detail) == "24_hours"
    assert deadline.effective_deadline(detail) == datetime(2026, 12, 22, 9, tzinfo=UTC)
    line = deadline.check(Sfn([due], [raised], [True]), "arn:sm", datetime(2026, 12, 21, 22, tzinfo=UTC), "dev")
    assert line["AlertsNearDeadline"] == 1.0
    hit = line["alerts"][0]
    assert hit["terrorism_financing"] and hit["deadline_at"] == due and hit["due_at"] == "2026-12-22T09:00:00Z"
    unflagged = deadline.check(Sfn([due], [raised]), "arn:sm", datetime(2026, 12, 21, 22, tzinfo=UTC), "dev")
    assert unflagged["AlertsNearDeadline"] == 0.0


def test_flag_never_pushes_an_earlier_deadline_later() -> None:
    detail = {"raised_at": "2026-12-21T09:00:00Z", "deadline_at": "2026-12-21T21:00:00Z", "terrorism_financing": True}
    assert deadline.effective_deadline(detail) == datetime(2026, 12, 21, 21, tzinfo=UTC)


def test_christmas_holidays_dont_count_as_a_business_day_of_warning() -> None:
    """Raised Wed 23 Dec 2026 in Sydney, due at the end of Wed 30 Dec. Christmas Day and the additional Boxing Day
    on Mon 28 don't count as time left, so the alarm comes on the morning of Wed 30, a business day out."""
    raised, due = "2026-12-23T00:00:00Z", "2026-12-30T12:59:59Z"
    eve = deadline.check(Sfn([due], [raised]), "arn:sm", datetime(2026, 12, 23, 22, tzinfo=UTC), "dev")
    assert eve["AlertsNearDeadline"] == 0.0
    # 09:00 Sydney on Mon 28 Dec, a holiday: Tue 29 and Wed 30 are left, so still two days.
    hol = deadline.check(Sfn([due], [raised]), "arn:sm", datetime(2026, 12, 27, 22, tzinfo=UTC), "dev")
    assert hol["AlertsNearDeadline"] == 0.0 and deadline.business_days_left(
        datetime(2026, 12, 27, 22, tzinfo=UTC), datetime(2026, 12, 30, 12, 59, 59, tzinfo=UTC)
    ) == pytest.approx(2.0, abs=0.001)
    # 09:00 Sydney on Wed 30 Dec: under a business day left.
    last = deadline.check(Sfn([due], [raised]), "arn:sm", datetime(2026, 12, 29, 22, tzinfo=UTC), "dev")
    assert last["AlertsNearDeadline"] == 1.0 and last["alerts"][0]["urgency"] == "3_business_days"


def test_easter_monday_isnt_counted_as_time_to_lodge() -> None:
    """Due at the end of Tue 30 Mar 2027. At 09:00 Sydney on Easter Monday only Tuesday remains: the watch alarms.
    Counting Monday as a working day, it would have waited until Tuesday."""
    due = "2027-03-30T12:59:59Z"
    now = datetime(2027, 3, 28, 22, tzinfo=UTC)  # 09:00 Mon 29 Mar in Sydney (AEDT ends on 4 Apr)
    line = deadline.check(Sfn([due], ["2027-03-24T00:00:00Z"]), "arn:sm", now, "dev")
    assert line["AlertsNearDeadline"] == 1.0
    assert line["alerts"][0]["days_left"] == 1.0


class AppConfig:
    def __init__(self) -> None:
        self.created: dict[str, Any] = {}
        self.deployed: dict[str, Any] = {}

    def list_applications(self) -> dict[str, Any]:
        return {"Items": [{"Name": "amla-dev", "Id": "app1"}, {"Name": "other", "Id": "x"}]}

    def list_environments(self, **kw: Any) -> dict[str, Any]:
        return {"Items": [{"Name": "dev", "Id": "env1"}]}

    def list_configuration_profiles(self, **kw: Any) -> dict[str, Any]:
        return {"Items": [{"Name": "flags", "Id": "prof1"}]}

    def list_deployment_strategies(self) -> dict[str, Any]:
        return {"Items": [{"Name": "amla-dev-all-at-once", "Id": "str1"}]}

    def list_hosted_configuration_versions(self, **kw: Any) -> dict[str, Any]:
        return {"Items": [{"VersionNumber": 7}]}

    def get_hosted_configuration_version(self, **kw: Any) -> dict[str, Any]:
        doc = json.loads((Path(__file__).resolve().parents[2] / "flags" / "dev.json").read_text())
        return {"Content": io.BytesIO(json.dumps(doc).encode())}

    def create_hosted_configuration_version(self, **kw: Any) -> dict[str, Any]:
        self.created = kw
        return {"VersionNumber": 8}

    def start_deployment(self, **kw: Any) -> dict[str, Any]:
        self.deployed = kw
        return {"DeploymentNumber": 3}


def test_kill_switch_changes_only_agents_enabled() -> None:
    ac = AppConfig()
    out = kill_switch.switch(ac, "dev", False, "INC-0001")
    new = json.loads(ac.created["Content"])
    old = json.loads((Path(__file__).resolve().parents[2] / "flags" / "dev.json").read_text())
    assert new["values"]["agents_enabled"]["enabled"] is False
    old["values"]["agents_enabled"]["enabled"] = False
    assert new == old, "nothing but the kill switch changes"
    assert ac.deployed["ConfigurationVersion"] == "8" and ac.deployed["DeploymentStrategyId"] == "str1"
    assert out == {"environment": "dev", "agents_enabled": False, "version": 8, "deployment": 3}


class _Body:
    def __init__(self, data: bytes) -> None:
        self.data = data

    def read(self) -> bytes:
        return self.data


class _FakeAppConfigData:
    def __init__(self, bodies: list[bytes]) -> None:
        self.bodies, self.sessions, self.tokens = bodies, [], []
        self.down = False

    def start_configuration_session(self, **kwargs: object) -> dict[str, str]:
        self.sessions.append(kwargs)
        return {"InitialConfigurationToken": "t0"}

    def get_latest_configuration(self, ConfigurationToken: str) -> dict[str, object]:  # noqa: N803 - boto3 shape
        if self.down:
            raise ConnectionError("AppConfig unavailable")
        self.tokens.append(ConfigurationToken)
        n = len(self.tokens)
        return {"NextPollConfigurationToken": f"t{n}", "Configuration": _Body(self.bodies[n - 1])}


def test_appconfig_reader_keeps_last_flags_when_unchanged() -> None:
    from aml_workflow.flags import AppConfigReader

    on = json.dumps({"agents_enabled": {"enabled": True}, "agent_triage_enabled": {"enabled": True}}).encode()
    off = json.dumps({"agents_enabled": {"enabled": False}, "agent_triage_enabled": {"enabled": True}}).encode()
    fake = _FakeAppConfigData([on, b"", off])
    t = iter([0.0, 20.0, 40.0])
    read = AppConfigReader(fake, "amla-dev", "dev", "flags", clock=lambda: next(t))
    assert read().agent_on("triage")
    assert read().agent_on("triage")  # empty body: nothing changed
    assert not read().agent_on("triage")  # kill switch flipped
    assert len(fake.sessions) == 1
    assert fake.tokens == ["t0", "t1", "t2"]


def test_appconfig_reader_fails_without_flags() -> None:
    from aml_workflow.flags import AppConfigReader

    with pytest.raises(RuntimeError):
        AppConfigReader(_FakeAppConfigData([b""]), "a", "e", "p")()


def test_appconfig_reader_polls_no_faster_than_the_session_allows() -> None:
    from aml_workflow.flags import AppConfigReader

    on = json.dumps({"agents_enabled": {"enabled": True}}).encode()
    off = json.dumps({"agents_enabled": {"enabled": False}}).encode()
    fake = _FakeAppConfigData([on, off])
    now = {"t": 0.0}
    read = AppConfigReader(fake, "a", "e", "p", clock=lambda: now["t"])
    assert read().on("agents_enabled")
    now["t"] = 10.0
    assert read().on("agents_enabled") and len(fake.tokens) == 1  # inside the 15-second poll interval
    now["t"] = 16.0
    assert not read().on("agents_enabled") and len(fake.tokens) == 2  # the kill switch shows within one interval


def test_appconfig_outage_keeps_last_flags_briefly_then_fails_closed() -> None:
    """Stale flags are used for at most a minute; after that the kill switch reads as on (decision 0081)."""
    from aml_workflow.flags import AppConfigReader

    on = json.dumps({"agents_enabled": {"enabled": True}, "agent_triage_enabled": {"enabled": True}}).encode()
    fake = _FakeAppConfigData([on])
    now = {"t": 0.0}
    read = AppConfigReader(fake, "a", "e", "p", clock=lambda: now["t"])
    assert read().agent_on("triage")
    fake.down = True
    now["t"] = 30.0
    assert read().agent_on("triage")  # AppConfig down for 30 seconds: last flags still stand
    now["t"] = 61.0
    flags = read()
    assert not flags.on("agents_enabled") and flags.on("agent_triage_enabled")  # only the kill switch is forced
    fake.down = False
    fake.bodies.append(b"")
    now["t"] = 70.0
    assert read().agent_on("triage")  # back as soon as AppConfig answers again


def _stamp() -> dict[str, Any]:
    """The pipeline's stamp for this checkout, with the local system's limits under its environment name."""
    from aml_shared import setup

    s = setup.compute(Path(__file__).resolve().parents[2])
    s["limits"] = s["limits"] | {"local": s["limits"]["dev"]}
    return setup.stamp(s, setup.setup_hash(s["config"], s["limits"]))


def test_setup_matching_its_release_raises_no_drift() -> None:
    s = LocalSystem(store(), setup=_stamp())
    s.assign(scenario_alert("structuring_tp")["alert_id"])
    checked = [m for m in s.metrics if m["event"] == "setup_checked"]
    assert len(checked) == 1 and checked[0]["SetupDrift"] == 0.0
    assert checked[0]["deployed_setup_hash"] == checked[0]["released_setup_hash"]


def test_a_limit_changed_outside_a_release_is_drift() -> None:
    s = LocalSystem(store(), setup=_stamp(), flag_overrides={"tokens_per_alert": 300000})
    s.assign(scenario_alert("structuring_tp")["alert_id"])
    checked = [m for m in s.metrics if m["event"] == "setup_checked"]
    assert checked[0]["SetupDrift"] == 1.0


def test_a_stamp_from_another_release_is_drift() -> None:
    stamp = _stamp() | {"released": "0" * 64}
    line = metrics.setup_checked("local", stamp, LocalSystem(store()).flags().values, "2027-01-01")
    assert line["SetupDrift"] == 1.0
    assert "SetupDrift" in {d["Name"] for d in line["_aws"]["CloudWatchMetrics"][0]["Metrics"]}


def test_no_stamp_no_setup_metric() -> None:
    s = LocalSystem(store())
    s.assign(scenario_alert("structuring_tp")["alert_id"])
    assert not [m for m in s.metrics if m["event"] == "setup_checked"]


def test_a_release_past_its_condition_expiry_is_drift() -> None:
    flags = LocalSystem(store()).flags().values
    stamp = _stamp() | {"expires": "2027-03-31"}
    assert metrics.setup_checked("local", stamp, flags, "2027-03-31")["SetupDrift"] == 0.0
    late = metrics.setup_checked("local", stamp, flags, "2027-04-01")
    assert late["SetupDrift"] == 1.0 and late["conditions_expired"] is True
