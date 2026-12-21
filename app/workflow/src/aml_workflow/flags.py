"""Runtime flags from AppConfig (spec Technology 6). Read fresh at every step, so the kill switch stops a run that's
already going, not just the next one."""

import json
import os
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Flags:
    values: dict[str, Any]

    def on(self, name: str) -> bool:
        return bool(self.values[name]["enabled"])

    def value(self, name: str) -> Any:
        return self.values[name]["value"]

    def agent_on(self, agent: str) -> bool:
        return self.on("agents_enabled") and self.on(f"agent_{agent}_enabled")

    def business_line_on(self, line: str) -> bool:
        """Whether the agents work this business line (decision 0094). Missing flag: every line, as before."""
        if "business_lines" not in self.values:
            return True
        return line in self.value("business_lines")

    def haiku_closures(self) -> bool:
        """Whether Haiku writes closures for likely false positives (decision 0095). Missing flag: off."""
        return "haiku_closures" in self.values and self.on("haiku_closures")

    @classmethod
    def from_file(cls, path: Path) -> "Flags":
        return cls(json.loads(path.read_text())["values"])


def _decode(body: bytes) -> dict[str, Any]:
    return {
        k: {"enabled": True, **v} if isinstance(v, dict) else {"enabled": bool(v)}
        for k, v in json.loads(body.decode()).items()
    }


POLL_SECONDS = 15
STALE_SECONDS = 60


class AppConfigReader:
    """Reads flags through the AppConfigData API (decision 0068). One session per warm Lambda. AppConfig sends an
    empty body when nothing has changed since the last poll, so the last content is kept and reused.

    How stale the flags can get (decision 0081): a warm Lambda polls at most every POLL_SECONDS, the session's
    minimum, and reuses the last flags in between. If AppConfig fails, the last flags are used for up to
    STALE_SECONDS; after that the kill switch reads as on, so runs go to the analyst by hand rather than run on flags
    nobody can change. With no flags at all it raises, and the step fails to the manual path.
    """

    def __init__(self, client: Any, app: str, env: str, profile: str, clock: Callable[[], float] = time.monotonic):
        self._client, self._ids, self._clock = client, (app, env, profile), clock
        self._token: str | None = None
        self._body: bytes = b""
        self._read_at: float | None = None

    def __call__(self) -> Flags:
        now = self._clock()
        if self._body and self._read_at is not None and now - self._read_at < POLL_SECONDS:
            return Flags(_decode(self._body))
        try:
            self._poll()
            self._read_at = now
        except Exception:
            if not self._body or self._read_at is None:
                raise
            if now - self._read_at > STALE_SECONDS:
                values = _decode(self._body)
                return Flags(values | {"agents_enabled": {"enabled": False}})
        if not self._body:
            raise RuntimeError("AppConfig returned no flags")
        return Flags(_decode(self._body))

    def _poll(self) -> None:
        if self._token is None:
            app, env, profile = self._ids
            self._token = self._client.start_configuration_session(
                ApplicationIdentifier=app,
                EnvironmentIdentifier=env,
                ConfigurationProfileIdentifier=profile,
                RequiredMinimumPollIntervalInSeconds=POLL_SECONDS,
            )["InitialConfigurationToken"]
        res = self._client.get_latest_configuration(ConfigurationToken=self._token)
        self._token = res["NextPollConfigurationToken"]
        body = res["Configuration"].read()
        if body:
            self._body = body


_reader: AppConfigReader | None = None


def appconfig() -> Flags:  # pragma: no cover - needs AWS; AppConfigReader is tested with a fake client
    global _reader
    if _reader is None:
        import boto3

        env = os.environ
        _reader = AppConfigReader(
            boto3.client("appconfigdata"),
            env["AML_APPCONFIG_APP"],
            env["AML_APPCONFIG_ENV"],
            env["AML_APPCONFIG_PROFILE"],
        )
    return _reader()
