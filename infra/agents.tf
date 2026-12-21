# Six agents on AgentCore Runtime (decision 0056), each its own container, running as its own role in the vended
# subnets. Each gets its model profile, guardrail version and, for investigators, the Gateway URL.

# One role and one workload identity per agent (decisions 0005 and 0080). The role is made inside the vended boundary,
# so CloudTrail names the agent and no agent can reach beyond the account.
module "agent_role" {
  for_each                 = toset(local.agents)
  source                   = "git::https://github.com/euginevd/landing-zones.git//modules/aws/app-role?ref=fa91f4b2a509d80a039ea0feb16403025091a1a4"
  prefix                   = local.name
  name                     = "agent-${each.key}"
  description              = "The ${each.key} agent's runtime"
  permissions_boundary_arn = module.vended.permissions_boundary_arn
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "bedrock-agentcore.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } }
    }]
  })
  inline_policies = {
    invoke-approved-models = local.agent_model_policy[each.key]
  }
}

resource "aws_bedrockagentcore_workload_identity" "agent" {
  for_each = toset(local.agents)
  name     = "${local.name}-${each.key}"
}

locals {
  investigators = ["diligence", "transactions", "screening"]
  model_actions = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream", "bedrock:Converse", "bedrock:ConverseStream"]
  guardrail_ref = { for a in local.agents : a => "${aws_bedrock_guardrail.agent[a].guardrail_arn}:${aws_bedrock_guardrail_version.agent[a].version}" }
  # Every model call must carry the agent's pinned guardrail version, so code in the runtime can't call the model
  # without it (decision 0081). The deny also covers any other grant the role picks up.
  agent_model_policy = { for a in local.agents : a => jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "InvokeOwnProfileWithGuardrail"
        Effect    = "Allow"
        Action    = local.model_actions
        Resource  = concat(local.profiles_of[a], ["arn:aws:bedrock:*::foundation-model/*", "arn:aws:bedrock:*:*:inference-profile/au.*"])
        Condition = { StringEquals = { "bedrock:GuardrailIdentifier" = local.guardrail_ref[a] } }
      },
      {
        Sid       = "NoModelCallWithoutGuardrail"
        Effect    = "Deny"
        Action    = local.model_actions
        Resource  = "*"
        Condition = { StringNotEquals = { "bedrock:GuardrailIdentifier" = local.guardrail_ref[a] } }
      },
      {
        Sid      = "Tools"
        Effect   = "Allow"
        Action   = "bedrock-agentcore:InvokeGateway"
        Resource = "arn:aws:bedrock-agentcore:*:${local.account_id}:gateway/*"
      },
    ]
  }) }
  runtime_env = {
    for a in local.agents : a => merge(
      {
        AML_AGENT                           = a
        AML_ENVIRONMENT                     = var.environment
        AML_MODEL                           = "bedrock"
        "AML_MODEL_PROFILE_ARN_${upper(a)}" = local.profile_for[a]
        "AML_GUARDRAIL_ID_${upper(a)}"      = aws_bedrock_guardrail.agent[a].guardrail_id
        "AML_GUARDRAIL_VERSION_${upper(a)}" = aws_bedrock_guardrail_version.agent[a].version
        AML_WORKLOAD_IDENTITY               = aws_bedrockagentcore_workload_identity.agent[a].name
        AML_PROMPT_ARN                      = aws_bedrockagent_prompt.agent[a].arn
      },
      contains(keys(local.closure_profile_for), a) ? { "AML_MODEL_PROFILE_ARN_${upper(a)}_CLOSURE" = local.closure_profile_for[a] } : {},
      contains(local.investigators, a) ? { AML_GATEWAY_URL = module.vended.gateway_url } : {},
    )
  }
}

# What a runtime needs beyond its role's model and tool policy: its image, its logs and traces, its
# guardrail and the key. Its model policy above names the app's own profile for its model (decision 0092).
resource "aws_iam_role_policy" "agent_runtime" {
  for_each = toset(local.agents)
  name     = "${local.name}-runtime"
  role     = module.agent_role[each.key].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Image", Effect = "Allow", Action = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"], Resource = aws_ecr_repository.this["agent-${each.key}"].arn },
      { Sid = "Registry", Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*" },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"], Resource = "${aws_cloudwatch_log_group.this["agent-${each.key}"].arn}:*" },
      { Sid = "Traces", Effect = "Allow", Action = ["xray:PutTraceSegments", "xray:PutTelemetryRecords", "xray:GetSamplingRules", "xray:GetSamplingTargets"], Resource = "*" },
      { Sid = "Metrics", Effect = "Allow", Action = ["cloudwatch:PutMetricData"], Resource = "*", Condition = { StringEquals = { "cloudwatch:namespace" = "bedrock-agentcore" } } },
      { Sid = "Guardrail", Effect = "Allow", Action = ["bedrock:ApplyGuardrail"], Resource = aws_bedrock_guardrail.agent[each.key].guardrail_arn },
      { Sid = "Prompt", Effect = "Allow", Action = ["bedrock:GetPrompt"], Resource = aws_bedrockagent_prompt.agent[each.key].arn },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt"], Resource = local.kms_key_arn },
    ]
  })
}

resource "aws_bedrockagentcore_agent_runtime" "agent" {
  for_each              = toset(local.agents)
  agent_runtime_name    = replace("${local.name}-${each.key}", "-", "_")
  description           = local.agent_config[each.key].name
  role_arn              = module.agent_role[each.key].arn
  environment_variables = local.runtime_env[each.key]

  agent_runtime_artifact {
    container_configuration {
      container_uri = "${aws_ecr_repository.this["agent-${each.key}"].repository_url}:${var.image_tag}"
    }
  }

  network_configuration {
    network_mode = local.in_vpc ? "VPC" : "PUBLIC"
    dynamic "network_mode_config" {
      for_each = local.in_vpc ? [1] : []
      content {
        subnets         = var.subnet_ids
        security_groups = [aws_security_group.app[0].id]
      }
    }
  }

  protocol_configuration {
    server_protocol = "HTTP"
  }

  depends_on = [aws_iam_role_policy.agent_runtime]
}
