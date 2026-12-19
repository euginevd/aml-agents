"""The app's kill switch (spec Operations 3 and 6, runbook docs/runbooks/kill-switch.md).

Turns `agents_enabled` off (or back on) in one environment's AppConfig flags by deploying a new hosted version of
the live configuration with only that flag changed, all at once. The workflow reads flags fresh at every step, so
runs in flight go to the manual path at their next step. Run by the `kill-switch` GitHub workflow with the
environment's deploy role; the next normal deploy re-applies flags/<env>.json, so the runbook also raises a pull
request to make the change stick.

    uv run python flags/kill_switch.py --env dev --state off
"""

import argparse
import json
import sys
from typing import Any

APP = "aml-agents-{env}"
PROFILE = "flags"
STRATEGY = "aml-agents-{env}-all-at-once"


def _find(items: list[dict[str, Any]], name: str, key: str = "Name") -> dict[str, Any]:
    found = [i for i in items if i[key] == name]
    if len(found) != 1:
        raise SystemExit(f"expected one {name}, found {len(found)}")
    return found[0]


def switch(client: Any, env: str, on: bool, reason: str) -> dict[str, Any]:
    app = _find(client.list_applications()["Items"], APP.format(env=env))
    environment = _find(client.list_environments(ApplicationId=app["Id"])["Items"], env)
    profile = _find(client.list_configuration_profiles(ApplicationId=app["Id"])["Items"], PROFILE)
    strategy = _find(client.list_deployment_strategies()["Items"], STRATEGY.format(env=env))
    latest = client.list_hosted_configuration_versions(
        ApplicationId=app["Id"], ConfigurationProfileId=profile["Id"], MaxResults=1
    )["Items"][0]
    current = client.get_hosted_configuration_version(
        ApplicationId=app["Id"], ConfigurationProfileId=profile["Id"], VersionNumber=latest["VersionNumber"]
    )
    doc = json.loads(current["Content"].read())
    doc["values"]["agents_enabled"]["enabled"] = on
    new = client.create_hosted_configuration_version(
        ApplicationId=app["Id"],
        ConfigurationProfileId=profile["Id"],
        Content=json.dumps(doc).encode(),
        ContentType="application/json",
        Description=f"Kill switch {'off' if on else 'on'}: {reason}"[:1024],
    )
    dep = client.start_deployment(
        ApplicationId=app["Id"],
        EnvironmentId=environment["Id"],
        DeploymentStrategyId=strategy["Id"],
        ConfigurationProfileId=profile["Id"],
        ConfigurationVersion=str(new["VersionNumber"]),
        Description=f"Kill switch: agents {'on' if on else 'off'}. {reason}"[:1024],
    )
    return {
        "environment": env,
        "agents_enabled": on,
        "version": new["VersionNumber"],
        "deployment": dep["DeploymentNumber"],
    }


def main(argv: list[str] | None = None) -> int:  # pragma: no cover - needs AWS
    p = argparse.ArgumentParser(description="Turn the agents off or on in one environment.")
    p.add_argument("--env", required=True, choices=["dev", "test", "prod"])
    p.add_argument("--state", required=True, choices=["off", "on"], help="off stops the agents")
    p.add_argument("--reason", required=True, help="incident or change reference")
    a = p.parse_args(argv)
    import boto3

    print(json.dumps(switch(boto3.client("appconfig"), a.env, a.state == "on", a.reason)))  # noqa: T201
    return 0


if __name__ == "__main__":
    sys.exit(main())
