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
    def __init__(self, deadlines: list[str]) -> None:
        self.inputs = {
            f"arn:ex:{i}": {"detail": {"alert_id": f"ALT-00000{i}", "deadline_at": d}} for i, d in enumerate(deadlines)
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
