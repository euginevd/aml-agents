# The repo's commands. Everything runs locally: no cloud credentials needed.

set shell := ["bash", "-euo", "pipefail", "-c"]

# Terraform never phones home for version checks.
export CHECKPOINT_DISABLE := "1"

web := "stubs/case-system/web"

# List the recipes
default:
    @just --list

# Lint, format, types, and generated files and README counts up to date
check: web-install tf-init
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy app flags data/src stubs/src evals/scorers evals/aml_evals
    uv run python flags/render.py --check
    uv run python -m aml_tools.gateway_schema --check
    uv run python -m aml_tools.gateway_policy --check
    uv run python scripts/readme_counts.py
    uv run python scripts/setup_hash.py
    uv run python scripts/release_gate.py --check
    npm --prefix {{web}} run typecheck
    terraform fmt -check -recursive infra
    terraform -chdir=infra validate -no-color
    uv run python infra/scripts/check_roles.py

# The Python checks and tests only: no Terraform init, no Node modules
check-python:
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy app flags data/src stubs/src evals/scorers evals/aml_evals
    uv run python flags/render.py --check
    uv run python -m aml_tools.gateway_schema --check
    uv run python -m aml_tools.gateway_policy --check
    uv run python scripts/readme_counts.py
    uv run python scripts/setup_hash.py
    uv run python scripts/release_gate.py --check
    uv run python infra/scripts/check_roles.py
    uv run pytest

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

# Pin the setup hash for a new version (decision 0087); a pinned version's hash never changes
setup-hash:
    uv run python scripts/setup_hash.py --write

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

# Scaffold an IAM role through the landing zone's app-role module: infra/role-<name>.tf (decision 0080)
new-role name service:
    #!/usr/bin/env bash
    set -euo pipefail
    [[ "{{name}}" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || { echo "name is lowercase words with dashes, like report-export" >&2; exit 1; }
    [[ "{{service}}" =~ ^[a-z0-9.-]+$ ]] || { echo "service is the AWS service that assumes the role, like lambda or states" >&2; exit 1; }
    file="infra/role-{{name}}.tf"
    [ ! -e "$file" ] || { echo "$file already exists" >&2; exit 1; }
    ref=$(grep -o 'modules/aws/app-role?ref=[0-9a-f]*' infra/roles.tf | head -1)
    key=$(echo "{{name}}" | tr '-' '_')
    {
      echo "# The {{name}} role: amla-<env>-{{name}}, inside the vended boundary. Add only the actions it needs."
      echo "module \"role_${key}\" {"
      echo "  source                   = \"git::https://github.com/euginevd/landing-zones.git//${ref}\""
      echo "  prefix                   = local.name"
      echo "  name                     = \"{{name}}\""
      echo "  permissions_boundary_arn = module.vended.permissions_boundary_arn"
      echo "  assume_role_policy = jsonencode({"
      echo "    Version   = \"2012-10-17\""
      echo "    Statement = [{ Effect = \"Allow\", Principal = { Service = \"{{service}}.amazonaws.com\" }, Action = \"sts:AssumeRole\", Condition = { StringEquals = { \"aws:SourceAccount\" = local.account_id } } }]"
      echo "  })"
      echo "  inline_policies = {"
      echo "    {{name}} = jsonencode({"
      echo "      Version   = \"2012-10-17\""
      echo "      Statement = [{ Effect = \"Allow\", Action = [\"s3:GetObject\"], Resource = [\"\${aws_s3_bucket.artefacts.arn}/*\"] }]"
      echo "    })"
      echo "  }"
      echo "}"
    } > "$file"
    terraform fmt "$file" >/dev/null
    echo "Wrote $file. Replace the example policy with what the role needs, use module.role_${key}.arn, then run just check."
