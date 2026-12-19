"""Runtime flags from AppConfig (spec Platform 6). Read fresh at every step, so the kill switch stops a run that's
already going, not just the next one."""

import json
import os
import urllib.request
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


def appconfig() -> Flags:  # pragma: no cover - needs the AppConfig Lambda extension
    """Through the AppConfig Lambda extension on localhost, which caches and polls (AWS's recommended path)."""
    app, env, profile = (os.environ[k] for k in ("AML_APPCONFIG_APP", "AML_APPCONFIG_ENV", "AML_APPCONFIG_PROFILE"))
    url = f"http://localhost:2772/applications/{app}/environments/{env}/configurations/{profile}"
    with urllib.request.urlopen(url, timeout=2) as res:  # noqa: S310 - the extension's local endpoint
        return Flags(
            {
                k: {"enabled": True, **v} if isinstance(v, dict) else {"enabled": bool(v)}
                for k, v in json.loads(res.read().decode()).items()
            }
        )
