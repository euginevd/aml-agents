#!/usr/bin/env bash
# The deploy gate (landing-zones docs/standards/ai-agents.md, spec Assurance 2 and 3). Reads the version's acceptance
# criteria first, then runs about 20 unit cases per agent (evals/cases/<agent>/), all 500 golden alerts and the
# red-team library through the whole system, and exits non-zero on any missed bar or failed case.
#
# Locally every agent runs on the model double and the judge is rule-based, so this proves the plumbing and the
# code-side controls, not model quality. The pipeline runs the same gate with `--model bedrock`.
# Pass --sample N for a quick run while working; the gate itself always runs the full set.
set -euo pipefail
cd "$(dirname "$0")/.."
# The criteria come from releases/criteria/<version>.yaml unless --criteria names another file (decision 0089).
uv run aml-evals "$@"
