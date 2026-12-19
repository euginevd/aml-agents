#!/usr/bin/env bash
# Plans one environment with the read-only plan role and writes plan.json for the policy checks (decision 0067).
#   TARGET_ENVIRONMENT=dev infra/scripts/plan.sh      (in the pipeline only)
set -euo pipefail
# shellcheck source=infra/scripts/env.sh
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"

terraform -chdir="$INFRA" plan -input=false -lock=false -out=tfplan
terraform -chdir="$INFRA" show -json tfplan > "$INFRA/plan.json"
echo "Plan written to infra/plan.json"
