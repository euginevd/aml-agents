# The tools behind the vended Gateway (spec Platform 11): one Lambda target, inside the VPC, serving every agent
# tool. The Gateway calls it with its vended role; the Lambda checks the run grant and Cedar on every call
# (decision 0049) and reaches the bank's systems, or the stubs, over HTTPS.

locals {
  bank_systems = ["case-system", "core-banking", "customer-kyc", "screening"]
  bank_urls = local.stubs ? {
    for s in local.bank_systems : s => "${aws_api_gateway_stage.stubs[0].invoke_url}/${s}"
  } : local.settings.bank_urls
  bank_env = { for s, u in local.bank_urls : "BANK_${upper(replace(s, "-", "_"))}_URL" => u }
}

data "aws_iam_policy_document" "lambda_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "tools" {
  name               = "${local.name}-tools"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json
}

resource "aws_iam_role_policy_attachment" "tools_vpc" {
  role       = aws_iam_role.tools.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy" "tools" {
  name = "tools"
  role = aws_iam_role.tools.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Grants", Effect = "Allow", Action = ["dynamodb:GetItem"], Resource = aws_dynamodb_table.grants.arn },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt"], Resource = local.kms_key_arn },
      { Sid = "Knowledge", Effect = "Allow", Action = ["bedrock:Retrieve"], Resource = aws_bedrockagent_knowledge_base.policy.arn },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.this["tools"].arn}:*" },
    ]
  })
}

resource "aws_lambda_function" "tools" {
  function_name = "${local.name}-tools"
  description   = "Gateway target for every agent tool"
  role          = aws_iam_role.tools.arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.this["tools"].repository_url}:${var.image_tag}"
  architectures = ["arm64"]
  memory_size   = 512
  timeout       = 30
  kms_key_arn   = local.kms_key_arn

  image_config {
    command = ["aml_tools.lambda_handler.handler"]
  }

  environment {
    variables = merge(local.bank_env, {
      AML_GRANT_TABLE         = aws_dynamodb_table.grants.name
      AML_KNOWLEDGE_BASE_ID   = aws_bedrockagent_knowledge_base.policy.id
      AML_ENVIRONMENT         = var.environment
      POWERTOOLS_SERVICE_NAME = "aml-tools"
    })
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
    log_group  = aws_cloudwatch_log_group.this["tools"].name
  }
}

# The vended gateway role invokes the target. Its name is fixed by the landing zone.
resource "aws_lambda_permission" "gateway" {
  statement_id  = "AllowVendedGateway"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.tools.function_name
  principal     = "arn:aws:iam::${local.account_id}:role/${module.vended.gateway_role_name}"
}

resource "aws_s3_object" "gateway_tools" {
  bucket       = aws_s3_bucket.this["artefacts"].id
  key          = "gateway/tools.json"
  source       = "${path.module}/gateway-tools.json"
  source_hash  = filemd5("${path.module}/gateway-tools.json")
  content_type = "application/json"
}

resource "aws_bedrockagentcore_gateway_target" "tools" {
  name               = "tools"
  description        = "Read-only bank system tools for the investigators"
  gateway_identifier = module.vended.gateway_id

  credential_provider_configuration {
    gateway_iam_role {}
  }

  target_configuration {
    mcp {
      lambda {
        lambda_arn = aws_lambda_function.tools.arn
        tool_schema {
          s3 {
            uri                     = "s3://${aws_s3_bucket.this["artefacts"].bucket}/${aws_s3_object.gateway_tools.key}"
            bucket_owner_account_id = local.account_id
          }
        }
      }
    }
  }
}
