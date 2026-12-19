#!/usr/bin/env bash
# The deploy gate (landing-zones docs/standards/ai-agents.md). Exits non-zero on any missed bar.
#
# Until the full runner lands (phase 7), the gate is the agent and workflow suites: the proof case end to end,
# a case per outcome, a planted injection, limits, the Checker's code checks and every workflow failure path,
# all against the stubs and the model double.
set -euo pipefail
cd "$(dirname "$0")/.."
uv run pytest -q -p no:cacheprovider tests/agents tests/workflow
