#!/usr/bin/env bash
# Deploys one environment with the vended deploy role (decision 0067). The pipeline is the only caller: nobody runs
# terraform apply by hand (AGENTS.md).
#   1. Create the image repositories first, so there's somewhere to push.
#   2. Build every image for linux/arm64, tagged with the commit, and push. Tags are immutable.
#   3. Apply everything else, pointing the runtimes and Lambdas at the new images.
#   4. Cut a numbered version of each prompt (no Terraform resource for that in provider 6.75).
#   5. Re-sync the policy knowledge base from the artefacts bucket.
set -euo pipefail
# shellcheck source=infra/scripts/env.sh
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
ROOT="$(cd "$INFRA/.." && pwd)"
tf() { terraform -chdir="$INFRA" "$@"; }

tf apply -input=false -auto-approve -target=aws_ecr_repository.this
repos="$(tf output -json repositories)"
registry="$(jq -r 'first(.[]) | split("/")[0]' <<<"$repos")"
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$registry"

build() { # build <repository key> <dockerfile> [build args...]
  local key=$1 file=$2; shift 2
  local url; url="$(jq -r --arg k "$key" '.[$k] // empty' <<<"$repos")"
  [ -n "$url" ] || return 0 # e.g. no stubs repository when stubs are off
  docker buildx build --platform linux/arm64 --provenance=true --sbom=true --push \
    -f "$ROOT/$file" -t "$url:$GITHUB_SHA" "$@" "$ROOT"
}
for agent in triage diligence transactions screening drafter checker; do
  build "agent-$agent" app/agents/Dockerfile --build-arg "AGENT=$agent"
done
build workflow app/Dockerfile.lambda --build-arg PACKAGE=aml-workflow
build tools app/Dockerfile.lambda --build-arg PACKAGE=aml-tools
build stubs stubs/Dockerfile

tf apply -input=false -auto-approve

for id in $(tf output -json prompts | jq -r '.[]'); do
  aws bedrock-agent create-prompt-version --region "$AWS_REGION" --prompt-identifier "$id" \
    --description "commit $GITHUB_SHA" --query version --output text
done

kb="$(tf output -json knowledge)"
aws bedrock-agent start-ingestion-job --region "$AWS_REGION" \
  --knowledge-base-id "$(jq -r .knowledge_base_id <<<"$kb")" \
  --data-source-id "$(jq -r .data_source_id <<<"$kb")" --query ingestionJob.status --output text
echo "Deployed ${TARGET_ENVIRONMENT} at ${GITHUB_SHA}"
