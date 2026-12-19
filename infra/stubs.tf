# The stub bank (deploy flag `stubs`: dev, test and the sandbox; blocked in prod). One function per system from the
# stubs image, behind a private REST API that only the app's VPC can reach (decision 0063). The case system raises
# alert.assigned on the intake bus and returns the analyst's decision to the workflow. Its state lives in the
# function, so it runs one at a time.

locals {
  stub_systems = local.bank_systems
}

resource "aws_iam_role" "stubs" {
  count              = local.stubs ? 1 : 0
  name               = "${local.name}-stubs"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json
}

resource "aws_iam_role_policy_attachment" "stubs_vpc" {
  count      = local.stubs ? 1 : 0
  role       = aws_iam_role.stubs[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy" "stubs" {
  count = local.stubs ? 1 : 0
  name  = "stubs"
  role  = aws_iam_role.stubs[0].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Intake", Effect = "Allow", Action = ["events:PutEvents"], Resource = aws_cloudwatch_event_bus.intake.arn },
      { Sid = "Decision", Effect = "Allow", Action = ["states:SendTaskSuccess", "states:SendTaskFailure"], Resource = aws_sfn_state_machine.workflow.arn },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = local.kms_key_arn },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = [for s in local.stub_systems : "${aws_cloudwatch_log_group.this["stub-${s}"].arn}:*"] },
    ]
  })
}

resource "aws_lambda_function" "stub" {
  for_each      = local.stubs ? toset(local.stub_systems) : toset([])
  function_name = "${local.name}-stub-${each.key}"
  description   = "Stub ${each.key} over synthetic data"
  role          = aws_iam_role.stubs[0].arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.this["stubs"].repository_url}:${var.image_tag}"
  architectures = ["arm64"]
  memory_size   = 1024
  timeout       = 30
  kms_key_arn   = local.kms_key_arn
  # The case system keeps alerts, packages and decisions in memory: one instance keeps them consistent.
  reserved_concurrent_executions = each.key == "case-system" ? 1 : 10

  image_config {
    command = ["aml_stubs.lambda_handler.handler"]
  }

  environment {
    variables = {
      STUB_SYSTEM   = each.key
      AML_EVENT_BUS = aws_cloudwatch_event_bus.intake.name
    }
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
    log_group  = aws_cloudwatch_log_group.this["stub-${each.key}"].name
  }
}

resource "aws_api_gateway_rest_api" "stubs" {
  count       = local.stubs ? 1 : 0
  name        = "${local.name}-stubs"
  description = "Stub bank systems, reachable only from the app's VPC"
  endpoint_configuration {
    types = ["PRIVATE"]
  }
}

resource "aws_api_gateway_rest_api_policy" "stubs" {
  count       = local.stubs && local.in_vpc ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.stubs[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Principal = "*", Action = "execute-api:Invoke", Resource = "${aws_api_gateway_rest_api.stubs[0].execution_arn}/*" },
      { Effect = "Deny", Principal = "*", Action = "execute-api:Invoke", Resource = "${aws_api_gateway_rest_api.stubs[0].execution_arn}/*", Condition = { StringNotEquals = { "aws:SourceVpc" = var.vpc_id } } },
    ]
  })
}

resource "aws_api_gateway_resource" "system" {
  for_each    = aws_lambda_function.stub
  rest_api_id = aws_api_gateway_rest_api.stubs[0].id
  parent_id   = aws_api_gateway_rest_api.stubs[0].root_resource_id
  path_part   = each.key
}

resource "aws_api_gateway_resource" "proxy" {
  for_each    = aws_api_gateway_resource.system
  rest_api_id = aws_api_gateway_rest_api.stubs[0].id
  parent_id   = each.value.id
  path_part   = "{proxy+}"
}

resource "aws_api_gateway_method" "proxy" {
  for_each      = aws_api_gateway_resource.proxy
  rest_api_id   = aws_api_gateway_rest_api.stubs[0].id
  resource_id   = each.value.id
  http_method   = "ANY"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "proxy" {
  for_each                = aws_api_gateway_method.proxy
  rest_api_id             = aws_api_gateway_rest_api.stubs[0].id
  resource_id             = each.value.resource_id
  http_method             = each.value.http_method
  integration_http_method = "POST"
  type                    = "AWS_PROXY"
  uri                     = aws_lambda_function.stub[each.key].invoke_arn
}

resource "aws_lambda_permission" "stubs_api" {
  for_each      = aws_lambda_function.stub
  statement_id  = "AllowStubsApi"
  action        = "lambda:InvokeFunction"
  function_name = each.value.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.stubs[0].execution_arn}/*/*/${each.key}/*"
}

resource "aws_api_gateway_deployment" "stubs" {
  count       = local.stubs ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.stubs[0].id
  triggers = {
    redeploy = sha1(jsonencode([for i in aws_api_gateway_integration.proxy : i.id]))
  }
  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_api_gateway_stage" "stubs" {
  count                = local.stubs ? 1 : 0
  rest_api_id          = aws_api_gateway_rest_api.stubs[0].id
  deployment_id        = aws_api_gateway_deployment.stubs[0].id
  stage_name           = "stubs"
  xray_tracing_enabled = true
}
