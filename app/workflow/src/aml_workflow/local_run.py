"""Loads the definition with local function names in place of the Terraform placeholders, and wires each name
to its step."""

import json
import re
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
    return Execution(definition(), resources)
