#!/usr/bin/env bash
# The deploy gate (landing-zones docs/standards/ai-agents.md). Exits non-zero on any missed bar.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -z "$(find app/agents -mindepth 1 -maxdepth 1 -type d 2>/dev/null)" ]; then
  echo "No agents yet, so no evals to run"
  exit 0
fi
echo "Agents exist but the eval runner isn't built yet" >&2
exit 1
