# The repo's commands. Everything runs locally: no cloud credentials needed.

set shell := ["bash", "-euo", "pipefail", "-c"]

# Terraform never phones home for version checks.
export CHECKPOINT_DISABLE := "1"

web := "stubs/case-system/web"

# List the recipes
default:
    @just --list

# Lint, format, types, and generated files up to date
check: web-install tf-init
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy app flags data/src stubs/src evals/scorers evals/aml_evals
    uv run python flags/render.py --check
    uv run python -m aml_tools.gateway_schema --check
    uv run python -m aml_tools.gateway_policy --check
    npm --prefix {{web}} run typecheck
    terraform fmt -check -recursive infra
    terraform -chdir=infra validate -no-color

# Unit, contract and integration tests, and Terraform tests with mocked providers
test: web-install tf-init
    uv run pytest
    npm --prefix {{web}} test
    terraform -chdir=infra test -no-color

# Score the agents against the golden set (exits non-zero on any missed bar)
eval:
    evals/run.sh

# Rebuild generated files (flags, the Gateway's tool schema and policies)
generate:
    uv run python flags/render.py
    uv run python -m aml_tools.gateway_schema
    uv run python -m aml_tools.gateway_policy

# Write the synthetic bank to data/out (same seed, same bank)
data seed="2026":
    uv run aml-data --seed {{seed}} --out data/out

# Run one synthetic alert through the real workflow and agents on this machine (default: the money mule proof case)
demo scenario="mule_proof_case" decision="approve":
    uv run aml-demo --scenario {{scenario}} --decision {{decision}}

# Run the stubs and the case system web app on http://127.0.0.1:8100
stubs: web-install
    npm --prefix {{web}} run build
    uv run aml-stubs --port 8100

[private]
web-install:
    [ -d {{web}}/node_modules ] || npm --prefix {{web}} ci --no-audit --no-fund

[private]
tf-init:
    [ -d infra/.terraform ] || terraform -chdir=infra init -backend=false -input=false -no-color >/dev/null

# Pipeline only: needs the vended plan role and variables. Locally, `just test` plans with mocked providers.
# Plan one environment against its account
plan env="dev":
    TARGET_ENVIRONMENT={{env}} infra/scripts/plan.sh
