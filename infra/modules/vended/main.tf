# What the landing zone vends into each account (spec Overview 4.1, Platform 11; decision 0040), found by name.
# With standalone on (sandbox only) it builds stand-ins with the same names instead. Never both.

terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

locals {
  lz = !var.standalone
  names = {
    boundary  = "${var.name}-boundary"
    gateway   = "${var.name}-syd-tools"
    profile   = "${var.name}-syd"
    memory    = replace("${var.name}_syd_memory", "-", "_")
    engine    = replace("${var.name}_syd_tools_policy", "-", "_")
    kms_alias = "alias/${var.name}"
  }
}

# Landing zone -------------------------------------------------------------------------------------------------
data "aws_kms_alias" "workload" {
  count = local.lz ? 1 : 0
  name  = local.names.kms_alias
}

# Application profiles have generated IDs, so the profile is found by name in the account's list.
data "aws_bedrock_inference_profiles" "app" {
  count = local.lz ? 1 : 0
  type  = "APPLICATION"
}

locals {
  vended_profile = local.lz ? one([
    for p in data.aws_bedrock_inference_profiles.app[0].inference_profile_summaries : p
    if p.inference_profile_name == local.names.profile
  ]) : null
}

# The provider has no data source for AgentCore gateways or memories, so the pipeline looks their IDs up by name
# with the AWS CLI and passes them in (decision 0060). The root module checks it did.

# Standalone stand-ins (sandbox only) ----------------------------------------------------------------------------
locals {
  trust = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "bedrock-agentcore.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = var.account_id } }
    }]
  })
}

# Same statements as the landing zone's boundary (landing-zones blueprints/ai-agent/aws/workload/boundary.tf).
resource "aws_iam_policy" "boundary" {
  count       = var.standalone ? 1 : 0
  name        = local.names.boundary
  description = "Stand-in for the landing zone's permissions boundary (sandbox only)"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "AgentWorkloadServicesInThisAccount"
        Effect = "Allow"
        Action = [
          "bedrock:*", "bedrock-agentcore:*", "s3:*", "s3vectors:*", "dynamodb:*", "states:*", "lambda:*", "events:*",
          "logs:*", "xray:*", "cloudwatch:*", "ecr:*", "appconfig:*", "firehose:*", "sqs:*", "sns:*", "execute-api:*",
          "ssm:GetParameter*", "secretsmanager:GetSecretValue", "kms:Decrypt", "kms:Encrypt", "kms:GenerateDataKey*",
          "kms:ReEncrypt*", "kms:DescribeKey", "ec2:CreateNetworkInterface", "ec2:DeleteNetworkInterface",
          "ec2:DescribeNetworkInterfaces", "ec2:DescribeSubnets", "ec2:DescribeSecurityGroups", "ec2:DescribeVpcs",
          "ec2:AssignPrivateIpAddresses", "ec2:UnassignPrivateIpAddresses",
        ]
        Resource  = "*"
        Condition = { StringEqualsIfExists = { "aws:ResourceAccount" = var.account_id } }
      },
      {
        Sid      = "ApprovedModels"
        Effect   = "Allow"
        Action   = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream", "bedrock:Converse", "bedrock:ConverseStream"]
        Resource = ["arn:aws:bedrock:*::foundation-model/*", "arn:aws:bedrock:*:*:inference-profile/au.*"]
      },
      {
        Sid      = "PassOwnAppRoles"
        Effect   = "Allow"
        Action   = "iam:PassRole"
        Resource = "arn:aws:iam::${var.account_id}:role/${var.name}-*"
      },
    ]
  })
}

resource "aws_iam_role" "gateway" {
  #checkov:skip=CKV_LZ_5: stand-in for the landing zone's own gateway role, sandbox only
  count              = var.standalone ? 1 : 0
  name               = "${var.name}-agent-gateway"
  assume_role_policy = local.trust
}

resource "aws_kms_key" "workload" {
  count               = var.standalone ? 1 : 0
  description         = "Stand-in for the landing zone's workload key (sandbox only)"
  enable_key_rotation = true
}

resource "aws_kms_alias" "workload" {
  count         = var.standalone ? 1 : 0
  name          = local.names.kms_alias
  target_key_id = aws_kms_key.workload[0].key_id
}

resource "aws_bedrock_inference_profile" "app" {
  count       = var.standalone ? 1 : 0
  name        = local.names.profile
  description = "Stand-in for the landing zone's application inference profile (sandbox only)"
  model_source {
    copy_from = "arn:aws:bedrock:${var.region}:${var.account_id}:inference-profile/${var.model_profile}"
  }
}

resource "aws_bedrockagentcore_gateway" "tools" {
  count           = var.standalone ? 1 : 0
  name            = local.names.gateway
  description     = "Stand-in for the landing zone's tool gateway (sandbox only)"
  authorizer_type = "AWS_IAM"
  protocol_type   = "MCP"
  role_arn        = aws_iam_role.gateway[0].arn
  kms_key_arn     = aws_kms_key.workload[0].arn

  # What the landing zone is asked to add to its gateway (decision 0073), enforced from the start here.
  policy_engine_configuration {
    arn  = aws_bedrockagentcore_policy_engine.tools[0].policy_engine_arn
    mode = "ENFORCE"
  }

  depends_on = [aws_iam_role_policy.gateway_policy_engine]
}

resource "aws_bedrockagentcore_policy_engine" "tools" {
  count              = var.standalone ? 1 : 0
  name               = local.names.engine
  description        = "Stand-in for the landing zone's policy engine on the tool gateway (sandbox only)"
  encryption_key_arn = aws_kms_key.workload[0].arn
}

resource "aws_iam_role_policy" "gateway_policy_engine" {
  count = var.standalone ? 1 : 0
  name  = "policy-engine"
  role  = aws_iam_role.gateway[0].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Engine", Effect = "Allow", Action = ["bedrock-agentcore:GetPolicyEngine"], Resource = aws_bedrockagentcore_policy_engine.tools[0].policy_engine_arn },
      {
        Sid      = "Authorize"
        Effect   = "Allow"
        Action   = ["bedrock-agentcore:AuthorizeAction", "bedrock-agentcore:PartiallyAuthorizeActions"]
        Resource = [aws_bedrockagentcore_policy_engine.tools[0].policy_engine_arn, "arn:aws:bedrock-agentcore:${var.region}:${var.account_id}:gateway/*"]
      },
    ]
  })
}

resource "aws_bedrockagentcore_memory" "this" {
  count                 = var.standalone ? 1 : 0
  name                  = local.names.memory
  description           = "Stand-in for the landing zone's short-term memory (sandbox only)"
  event_expiry_duration = 30
  encryption_key_arn    = aws_kms_key.workload[0].arn
}
