# Log groups on the vended key. Run logs keep the settings' retention; the audit lines are also copied to the audit
# bucket, which keeps them seven years (decision 0027).

locals {
  log_groups = merge(
    { for s in local.steps : "step-${s}" => "/aws/lambda/${local.name}-step-${s}" },
    { tools = "/aws/lambda/${local.name}-tools", workflow = "/aws/vendedlogs/states/${local.name}-workflow" },
    { deadline-watch = "/aws/lambda/${local.name}-deadline-watch", tripwire-monitor = "/aws/lambda/${local.name}-tripwire-monitor" },
    { for a in local.agents : "agent-${a}" => "/aws/bedrock-agentcore/runtimes/${local.name}-${a}" },
    local.stubs ? { for s in local.stub_systems : "stub-${s}" => "/aws/lambda/${local.name}-stub-${s}" } : {},
  )
}

resource "aws_cloudwatch_log_group" "this" {
  for_each          = local.log_groups
  name              = each.value
  retention_in_days = local.settings.log_retention_days
  kms_key_id        = local.kms_key_arn
}
