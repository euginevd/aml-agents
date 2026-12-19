# The repo's commands. Everything runs locally: no cloud credentials needed.

set shell := ["bash", "-euo", "pipefail", "-c"]

web := "stubs/case-system/web"

# List the recipes
default:
    @just --list

# Lint, format, types, and generated files up to date
check: web-install
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy app flags data/src stubs/src evals/scorers evals/aml_evals
    uv run python flags/render.py --check
    npm --prefix {{web}} run typecheck

# Unit, contract and integration tests
test: web-install
    uv run pytest
    npm --prefix {{web}} test

# Score the agents against the golden set (exits non-zero on any missed bar)
eval:
    evals/run.sh

# Rebuild generated files (flags)
generate:
    uv run python flags/render.py

# Write the synthetic bank to data/out (same seed, same bank)
data seed="2026":
    uv run aml-data --seed {{seed}} --out data/out

# Run the stubs and the case system web app on http://127.0.0.1:8100
stubs: web-install
    npm --prefix {{web}} run build
    uv run aml-stubs --port 8100

[private]
web-install:
    [ -d {{web}}/node_modules ] || npm --prefix {{web}} ci --no-audit --no-fund
