# Every IAM role the app makes, through the landing zone's app-role module (decision 0080, landing-zones aws/0021).
# It names each one amla-<env>-<name> and attaches the vended permissions boundary; the deploy role can make no other
# kind. Policies stay beside the resources that use them. A new role: `just new-role <name> <service>`.

locals {
  app_roles = merge(
    {
      tools       = { name = "tools", trust = data.aws_iam_policy_document.lambda_trust.json }
      deadline    = { name = "deadline-watch", trust = data.aws_iam_policy_document.lambda_trust.json }
      tripwire    = { name = "tripwire-monitor", trust = data.aws_iam_policy_document.lambda_trust.json }
      steps       = { name = "workflow-steps", trust = data.aws_iam_policy_document.lambda_trust.json }
      workflow    = { name = "workflow", trust = data.aws_iam_policy_document.states_trust.json }
      evaluations = { name = "evaluations", trust = data.aws_iam_policy_document.evaluations_trust.json }
      knowledge = { name = "knowledge", trust = jsonencode({
        Version = "2012-10-17"
        Statement = [{
          Effect    = "Allow"
          Principal = { Service = "bedrock.amazonaws.com" }
          Action    = "sts:AssumeRole"
          Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } }
        }]
      }) }
      replication = { name = "s3-replication", trust = jsonencode({
        Version = "2012-10-17"
        Statement = [{
          Effect    = "Allow"
          Principal = { Service = "s3.amazonaws.com" }
          Action    = "sts:AssumeRole"
          Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } }
        }]
      }) }
      audit_delivery = { name = "audit-delivery", trust = jsonencode({
        Version   = "2012-10-17"
        Statement = [{ Effect = "Allow", Principal = { Service = "firehose.amazonaws.com" }, Action = "sts:AssumeRole", Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } } }]
      }) }
      logs_to_firehose = { name = "logs-to-firehose", trust = jsonencode({
        Version   = "2012-10-17"
        Statement = [{ Effect = "Allow", Principal = { Service = "logs.amazonaws.com" }, Action = "sts:AssumeRole", Condition = { StringLike = { "aws:SourceArn" = "arn:aws:logs:${var.region}:${local.account_id}:*" } } }]
      }) }
      intake = { name = "intake", trust = jsonencode({
        Version   = "2012-10-17"
        Statement = [{ Effect = "Allow", Principal = { Service = "events.amazonaws.com" }, Action = "sts:AssumeRole", Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } } }]
      }) }
    },
    local.stubs ? { stubs = { name = "stubs", trust = data.aws_iam_policy_document.lambda_trust.json } } : {},
  )
}

module "role" {
  for_each                 = local.app_roles
  source                   = "git::https://github.com/euginevd/landing-zones.git//modules/aws/app-role?ref=fa91f4b2a509d80a039ea0feb16403025091a1a4"
  prefix                   = local.name
  name                     = each.value.name
  permissions_boundary_arn = module.vended.permissions_boundary_arn
  assume_role_policy       = each.value.trust
}
