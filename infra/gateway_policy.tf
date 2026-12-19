# The first Cedar layer, enforced by AgentCore Policy at the vended Gateway (decision 0073): each agent role may
# call only its own tools, and only with a run grant. The policies come from infra/gateway-policies.json, generated
# from the tool registry. The landing zone owns the engine and attaches it to its gateway; until it vends one,
# policy_engine_id is empty, nothing is built here, and the Cedar check in the tools Lambda stands alone.

locals {
  gateway_policies = {
    for p in jsondecode(file("${path.module}/gateway-policies.json")) : p.name => merge(p, {
      statement = replace(replace(replace(p.statement,
        "{{account_id}}", local.account_id),
        "{{name}}", local.name),
      "{{gateway_arn}}", module.vended.gateway_arn)
    })
  }
}

resource "aws_bedrockagentcore_policy" "gateway" {
  for_each         = local.standalone || var.policy_engine_id != "" ? local.gateway_policies : {}
  name             = replace("${local.name}_${each.key}", "-", "_")
  description      = each.value.description
  policy_engine_id = module.vended.policy_engine_id
  validation_mode  = "FAIL_ON_ANY_FINDINGS"

  definition {
    cedar {
      statement = each.value.statement
    }
  }

  # Policies are checked against the target's tool schema when they're created.
  depends_on = [aws_bedrockagentcore_gateway_target.tools]
}
