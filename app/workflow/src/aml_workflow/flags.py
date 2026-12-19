"""Runtime flags from AppConfig (spec Platform 6). Read fresh at every step, so the kill switch stops a run that's
already going, not just the next one."""

import json
import os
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

    @classmethod
    def from_file(cls, path: Path) -> "Flags":
        return cls(json.loads(path.read_text())["values"])


def _decode(body: bytes) -> dict[str, Any]:
    return {
        k: {"enabled": True, **v} if isinstance(v, dict) else {"enabled": bool(v)}
        for k, v in json.loads(body.decode()).items()
    }


class AppConfigReader:
    """Reads flags through the AppConfigData API (decision 0068). One session per warm Lambda. AppConfig sends an
    empty body when nothing has changed since the last poll, so the last content is kept and reused."""

    def __init__(self, client: Any, app: str, env: str, profile: str) -> None:
        self._client, self._ids = client, (app, env, profile)
        self._token: str | None = None
        self._body: bytes = b""

    def __call__(self) -> Flags:
        if self._token is None:
            app, env, profile = self._ids
            self._token = self._client.start_configuration_session(
                ApplicationIdentifier=app,
                EnvironmentIdentifier=env,
                ConfigurationProfileIdentifier=profile,
                RequiredMinimumPollIntervalInSeconds=15,
            )["InitialConfigurationToken"]
        res = self._client.get_latest_configuration(ConfigurationToken=self._token)
        self._token = res["NextPollConfigurationToken"]
        body = res["Configuration"].read()
        if body:
            self._body = body
        if not self._body:
            raise RuntimeError("AppConfig returned no flags")
        return Flags(_decode(self._body))


_reader: AppConfigReader | None = None


def appconfig() -> Flags:  # pragma: no cover - needs AWS; AppConfigReader is tested with a fake client
    global _reader
    if _reader is None:
        import boto3

        _reader = AppConfigReader(
            boto3.client("appconfigdata"),
            *(os.environ[k] for k in ("AML_APPCONFIG_APP", "AML_APPCONFIG_ENV", "AML_APPCONFIG_PROFILE")),
        )
    return _reader()
