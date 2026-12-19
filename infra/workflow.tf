# The workflow (decision 0055): one Lambda per step from the workflow image, the state machine from
# app/workflow/statemachine.asl.json, and the intake rule that starts a run when the case system raises
# alert.assigned.

locals {
  steps = ["intake", "triage", "investigate", "leads", "draft", "check", "package", "manual", "hold_token", "decision", "timed_out"]
  step_env = merge(local.bank_env, {
    AML_ENVIRONMENT       = var.environment
    AML_RUN_BUCKET        = aws_s3_bucket.this["audit"].bucket
    AML_GRANT_TABLE       = aws_dynamodb_table.grants.name
    AML_KNOWLEDGE_BASE_ID = aws_bedrockagent_knowledge_base.policy.id
    AML_APPCONFIG_APP     = aws_appconfig_application.this.name
    AML_APPCONFIG_ENV     = aws_appconfig_environment.this.name
    AML_APPCONFIG_PROFILE = aws_appconfig_configuration_profile.flags.name
    }, {
    for a in local.agents : "AML_RUNTIME_ARN_${upper(a)}" => aws_bedrockagentcore_agent_runtime.agent[a].agent_runtime_arn
  })
}

resource "aws_iam_role" "steps" {
  name               = "${local.name}-workflow-steps"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json
}

resource "aws_iam_role_policy_attachment" "steps_vpc" {
  role       = aws_iam_role.steps.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy" "steps" {
  name = "workflow-steps"
  role = aws_iam_role.steps.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "RunDocuments", Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject"], Resource = "${aws_s3_bucket.this["audit"].arn}/runs/*" },
      { Sid = "ListRuns", Effect = "Allow", Action = ["s3:ListBucket"], Resource = aws_s3_bucket.this["audit"].arn, Condition = { StringLike = { "s3:prefix" = ["runs/*"] } } },
      { Sid = "Grants", Effect = "Allow", Action = ["dynamodb:PutItem", "dynamodb:DeleteItem"], Resource = aws_dynamodb_table.grants.arn },
      { Sid = "Agents", Effect = "Allow", Action = ["bedrock-agentcore:InvokeAgentRuntime"], Resource = [for r in aws_bedrockagentcore_agent_runtime.agent : "${r.agent_runtime_arn}*"] },
      { Sid = "Knowledge", Effect = "Allow", Action = ["bedrock:Retrieve"], Resource = aws_bedrockagent_knowledge_base.policy.arn },
      { Sid = "Flags", Effect = "Allow", Action = ["appconfig:StartConfigurationSession", "appconfig:GetLatestConfiguration"], Resource = "arn:aws:appconfig:${var.region}:${local.account_id}:application/${aws_appconfig_application.this.id}/*" },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = local.kms_key_arn },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = [for s in local.steps : "${aws_cloudwatch_log_group.this["step-${s}"].arn}:*"] },
    ]
  })
}

resource "aws_lambda_function" "step" {
  for_each      = toset(local.steps)
  function_name = "${local.name}-step-${each.key}"
  description   = "Workflow step: ${each.key}"
  role          = aws_iam_role.steps.arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.this["workflow"].repository_url}:${var.image_tag}"
  architectures = ["arm64"]
  memory_size   = contains(["investigate", "check"], each.key) ? 1024 : 512
  # Agent steps wait on a runtime; the rest are quick. The state machine's own timeouts sit above these.
  timeout     = contains(["triage", "investigate", "draft", "check"], each.key) ? 900 : 60
  kms_key_arn = local.kms_key_arn

  image_config {
    command = ["aml_workflow.lambda_handler.handler"]
  }

  environment {
    variables = merge(local.step_env, { AML_STEP = each.key })
  }

  dynamic "vpc_config" {
    for_each = local.in_vpc ? [1] : []
    content {
      subnet_ids         = var.subnet_ids
      security_group_ids = [aws_security_group.app[0].id]
    }
  }

  tracing_config {
    mode = "Active"
  }

  logging_config {
    log_format = "JSON"
    log_group  = aws_cloudwatch_log_group.this["step-${each.key}"].name
  }
}

# State machine ---------------------------------------------------------------------------------------------------
data "aws_iam_policy_document" "states_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["states.amazonaws.com"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [local.account_id]
    }
  }
}

resource "aws_iam_role" "workflow" {
  name               = "${local.name}-workflow"
  assume_role_policy = data.aws_iam_policy_document.states_trust.json
}

resource "aws_iam_role_policy" "workflow" {
  name = "workflow"
  role = aws_iam_role.workflow.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Steps", Effect = "Allow", Action = ["lambda:InvokeFunction"], Resource = [for f in aws_lambda_function.step : f.arn] },
      { Sid = "Traces", Effect = "Allow", Action = ["xray:PutTraceSegments", "xray:PutTelemetryRecords", "xray:GetSamplingRules", "xray:GetSamplingTargets"], Resource = "*" },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogDelivery", "logs:GetLogDelivery", "logs:UpdateLogDelivery", "logs:DeleteLogDelivery", "logs:ListLogDeliveries", "logs:PutResourcePolicy", "logs:DescribeResourcePolicies", "logs:DescribeLogGroups"], Resource = "*" },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = local.kms_key_arn },
    ]
  })
}

resource "aws_sfn_state_machine" "workflow" {
  name     = "${local.name}-workflow"
  role_arn = aws_iam_role.workflow.arn
  type     = "STANDARD"
  definition = templatefile("${path.module}/../app/workflow/statemachine.asl.json", {
    for s in local.steps : "step_${s}" => aws_lambda_function.step[s].arn
  })

  logging_configuration {
    log_destination        = "${aws_cloudwatch_log_group.this["workflow"].arn}:*"
    include_execution_data = false
    level                  = "ERROR"
  }

  tracing_configuration {
    enabled = true
  }

  encryption_configuration {
    type                              = "CUSTOMER_MANAGED_KMS_KEY"
    kms_key_id                        = local.kms_key_arn
    kms_data_key_reuse_period_seconds = 300
  }
}

# Intake ----------------------------------------------------------------------------------------------------------
# The case system puts alert.assigned on the app's bus; in a bank its account gets PutEvents on this bus.
resource "aws_cloudwatch_event_bus" "intake" {
  name               = "${local.name}-intake"
  kms_key_identifier = local.kms_key_arn
}

resource "aws_cloudwatch_event_rule" "assigned" {
  name           = "${local.name}-alert-assigned"
  description    = "Starts a workflow run when an analyst is assigned an alert"
  event_bus_name = aws_cloudwatch_event_bus.intake.name
  event_pattern = jsonencode({
    "detail-type" = ["alert.assigned"]
    detail        = { alert_type = jsondecode(file("${path.module}/../schemas/common.v1.json"))["$defs"].typology.enum }
  })
}

resource "aws_iam_role" "intake" {
  name = "${local.name}-intake"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "events.amazonaws.com" }, Action = "sts:AssumeRole", Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } } }]
  })
}

resource "aws_iam_role_policy" "intake" {
  name = "start-workflow"
  role = aws_iam_role.intake.name
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "states:StartExecution", Resource = aws_sfn_state_machine.workflow.arn }]
  })
}

resource "aws_cloudwatch_event_target" "workflow" {
  rule           = aws_cloudwatch_event_rule.assigned.name
  event_bus_name = aws_cloudwatch_event_bus.intake.name
  arn            = aws_sfn_state_machine.workflow.arn
  role_arn       = aws_iam_role.intake.arn
  retry_policy {
    maximum_event_age_in_seconds = 3600
    maximum_retry_attempts       = 10
  }
}
