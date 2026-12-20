#!/usr/bin/env bash
# Shared by plan.sh and deploy.sh (decision 0067). Turns the landing zone's GitHub environment variables into
# Terraform inputs, looks up the vended IDs the landing zone doesn't publish, and initialises the vended backend.
# Only the pipeline runs this, with the role the landing zone vends. Never run it with your own credentials.
set -euo pipefail

: "${TARGET_ENVIRONMENT:?the environment to plan or deploy: dev, test or prod}"
: "${AWS_REGION:?vended AWS_REGION}"
: "${STATE_BUCKET:?vended STATE_BUCKET}"
: "${GITHUB_REPOSITORY:?set by GitHub Actions}"
: "${GITHUB_SHA:?set by GitHub Actions}"
: "${TAGS_JSON:?vended TAGS_JSON}"
: "${VPC_ID:?vended VPC_ID}"
: "${SUBNET_IDS_JSON:?vended SUBNET_IDS_JSON}"
: "${PERMISSIONS_BOUNDARY_ARN:?vended PERMISSIONS_BOUNDARY_ARN}"

INFRA="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export TF_IN_AUTOMATION=1 CHECKPOINT_DISABLE=1

# TAGS_JSON carries the six mandatory tags plus repo and backup; the pipeline stamps the commit (decisions 0059, 0071).
export TF_VAR_environment="$TARGET_ENVIRONMENT"
export TF_VAR_region="$AWS_REGION"
export TF_VAR_tags="$TAGS_JSON"
export TF_VAR_commit="$GITHUB_SHA"
export TF_VAR_image_tag="$GITHUB_SHA"
export TF_VAR_vpc_id="$VPC_ID"
export TF_VAR_subnet_ids="$SUBNET_IDS_JSON"
export TF_VAR_permissions_boundary_arn="$PERMISSIONS_BOUNDARY_ARN"

# The setup stamp (decision 0087): refuses a checkout whose setup changed without a version bump, and gives the
# workflow what it needs to raise the setup drift alarm.
if ! TF_VAR_setup="$(cd "$INFRA/.." && uv run --frozen python scripts/setup_hash.py --stamp)"; then
  echo "::error::The setup hash doesn't match its pin for this version: see scripts/setup_hash.py." >&2
  exit 1
fi
export TF_VAR_setup

# The landing zone names the gateway and memory but doesn't publish their IDs yet (asked for in decision 0060).
gateway_name="amla-${TARGET_ENVIRONMENT}-syd-tools"
memory_prefix="amla_${TARGET_ENVIRONMENT}_syd_memory-"
TF_VAR_gateway_id="${GATEWAY_ID:-$(aws bedrock-agentcore-control list-gateways --region "$AWS_REGION" \
  --query "items[?name=='${gateway_name}'].gatewayId | [0]" --output text)}"
TF_VAR_memory_id="${MEMORY_ID:-$(aws bedrock-agentcore-control list-memories --region "$AWS_REGION" \
  --query "memories[?starts_with(id, '${memory_prefix}')].id | [0]" --output text)}"
export TF_VAR_gateway_id TF_VAR_memory_id
for v in TF_VAR_gateway_id TF_VAR_memory_id; do
  case "${!v}" in "" | None) echo "::error::${v#TF_VAR_} not found: has the landing zone vended ${TARGET_ENVIRONMENT}?" >&2; exit 1 ;; esac
done

# The policy engine is optional in dev and test until the landing zone vends it (decision 0073): empty means the
# Lambda's Cedar check stands alone and no gateway policies are written. Prod fails closed (decision 0081).
engine_name="amla_${TARGET_ENVIRONMENT}_syd_tools_policy"
TF_VAR_policy_engine_id="${POLICY_ENGINE_ID:-$(aws bedrock-agentcore-control list-policy-engines --region "$AWS_REGION" \
  --query "policyEngines[?name=='${engine_name}'].policyEngineId | [0]" --output text)}"
case "$TF_VAR_policy_engine_id" in None) TF_VAR_policy_engine_id="" ;; esac
export TF_VAR_policy_engine_id
if [ -z "$TF_VAR_policy_engine_id" ]; then
  if [ "$TARGET_ENVIRONMENT" = "prod" ]; then
    echo "::error::No policy engine named ${engine_name}: prod needs AgentCore Policy enforcing at the Gateway." >&2
    exit 1
  fi
  echo "::notice::No policy engine named ${engine_name}: Cedar is checked in the tools Lambda only." >&2
elif [ "$TARGET_ENVIRONMENT" = "prod" ]; then
  mode="$(aws bedrock-agentcore-control get-gateway --region "$AWS_REGION" --gateway-identifier "$TF_VAR_gateway_id" \
    --query "policyEngineConfiguration.mode" --output text)"
  if [ "$mode" != "ENFORCE" ]; then
    echo "::error::The prod Gateway's policy engine is in ${mode:-no} mode, not ENFORCE." >&2
    exit 1
  fi
fi

terraform -chdir="$INFRA" init -input=false \
  -backend-config="bucket=${STATE_BUCKET}" \
  -backend-config="key=${GITHUB_REPOSITORY}/${TARGET_ENVIRONMENT}.tfstate" \
  -backend-config="region=${AWS_REGION}" \
  -backend-config="use_lockfile=true"
