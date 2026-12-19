# The repo's commands. Everything runs locally: no cloud credentials needed.

set shell := ["bash", "-euo", "pipefail", "-c"]

# List the recipes
default:
    @just --list

# Lint, format and type checks
check:
    uv run ruff check .
    uv run ruff format --check .

# Unit, contract and integration tests
test:
    uv run pytest

# Score the agents against the golden set (exits non-zero on any missed bar)
eval:
    evals/run.sh
