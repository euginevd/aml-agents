"""Loads the definition with local function names in place of the Terraform placeholders, and wires each name
to its step."""

import json
import re
from datetime import UTC
from pathlib import Path
from typing import Any

from aml_workflow.local import Execution
from aml_workflow.steps import STEPS, Deps

DEFINITION = Path(__file__).resolve().parents[2] / "statemachine.asl.json"
ARN = "arn:aws:lambda:ap-southeast-2:000000000000:function:aml-agents-local-wf-{}"


def definition() -> dict[str, Any]:
    text = re.sub(r"\$\{step_(\w+)\}", lambda m: ARN.format(m.group(1).replace("_", "-")), DEFINITION.read_text())
    doc: dict[str, Any] = json.loads(text)
    return doc


def execution(deps: Deps) -> Execution:
    def wrap(step: str) -> Any:
        def call(event: dict[str, Any]) -> Any:
            return STEPS[step](deps, event)

        return call

    resources = {ARN.format(name.replace("_", "-")).split(":")[-1]: wrap(name) for name in STEPS}
    # The execution's start time comes from the same clock as the steps, as Step Functions' does in AWS.
    start = deps.now().astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return Execution(definition(), resources, start_time=start)
