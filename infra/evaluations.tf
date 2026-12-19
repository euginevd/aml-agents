# Online evaluation (decision 0074): AgentCore Evaluations scores a sample of the six runtimes' traces after deploy,
# with AWS's built-in judges and our tipping-off judge, so drift shows up between releases. The deploy gate
# (`just eval`) is unchanged. Which judges is evals/online/evaluators.yaml; sampling and on/off are per environment.

locals {
  online         = yamldecode(file("${path.module}/../evals/online/evaluators.yaml"))
  eval_judge     = local.own_profiles["opus"]
  eval_services  = [for a in local.agents : "${aws_bedrockagentcore_agent_runtime.agent[a].agent_runtime_name}.DEFAULT"]
  eval_log_names = [for a in local.agents : aws_cloudwatch_log_group.this["agent-${a}"].name]
}

data "aws_iam_policy_document" "evaluations_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["bedrock-agentcore.amazonaws.com"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [local.account_id]
    }
    condition {
      test     = "ArnLike"
      variable = "aws:SourceArn"
      values = [
        "arn:aws:bedrock-agentcore:${var.region}:${local.account_id}:evaluator/*",
        "arn:aws:bedrock-agentcore:${var.region}:${local.account_id}:online-evaluation-config/*",
      ]
    }
  }
}

resource "aws_iam_role" "evaluations" {
  name               = "${local.name}-evaluations"
  assume_role_policy = data.aws_iam_policy_document.evaluations_trust.json
}

# Read the traces, write the scores, and call the Opus judge in Australia only.
resource "aws_iam_role_policy" "evaluations" {
  name = "evaluations"
  role = aws_iam_role.evaluations.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "ReadTraces", Effect = "Allow", Action = ["logs:DescribeLogGroups", "logs:StartQuery", "logs:GetQueryResults"], Resource = "*" },
      {
        Sid      = "WriteScores"
        Effect   = "Allow"
        Action   = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "arn:aws:logs:${var.region}:${local.account_id}:log-group:/aws/bedrock-agentcore/evaluations/*"
      },
      {
        Sid      = "IndexSpans"
        Effect   = "Allow"
        Action   = ["logs:DescribeIndexPolicies", "logs:PutIndexPolicy"]
        Resource = ["arn:aws:logs:${var.region}:${local.account_id}:log-group:aws/spans", "arn:aws:logs:${var.region}:${local.account_id}:log-group:aws/spans:*"]
      },
      {
        Sid    = "Judge"
        Effect = "Allow"
        Action = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"]
        Resource = [
          "arn:aws:bedrock:${var.region}:${local.account_id}:inference-profile/${local.eval_judge}",
          "arn:aws:bedrock:ap-southeast-2::foundation-model/*",
          "arn:aws:bedrock:ap-southeast-4::foundation-model/*",
        ]
      },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = local.kms_key_arn },
    ]
  })
}

resource "aws_bedrockagentcore_evaluator" "custom" {
  for_each       = local.online.custom
  evaluator_name = replace("${local.name}_${each.key}", "-", "_")
  description    = each.value.description
  level          = each.value.level
  kms_key_arn    = local.kms_key_arn

  evaluator_config {
    llm_as_a_judge {
      instructions = file("${path.module}/../evals/online/${each.value.instructions_file}")
      model_config {
        bedrock_evaluator_model_config {
          model_id = local.eval_judge
          inference_config {
            temperature = 0
            max_tokens  = 1024
          }
        }
      }
      rating_scale {
        dynamic "categorical" {
          for_each = each.value.scale
          content {
            label      = categorical.value.label
            definition = categorical.value.definition
          }
        }
      }
    }
  }
}

resource "aws_bedrockagentcore_online_evaluation_config" "agents" {
  online_evaluation_config_name = replace("${local.name}_agents", "-", "_")
  description                   = "Scores a sample of the six agents' live traces (decision 0074)"
  evaluation_execution_role_arn = aws_iam_role.evaluations.arn
  enable_on_create              = local.settings.online_evals

  data_source_config {
    cloudwatch_logs {
      log_group_names = local.eval_log_names
      service_names   = local.eval_services
    }
  }

  dynamic "evaluator" {
    for_each = toset(concat(local.online.builtin, [for e in aws_bedrockagentcore_evaluator.custom : e.evaluator_id]))
    content {
      evaluator_id = evaluator.value
    }
  }

  rule {
    sampling_config {
      sampling_percentage = local.settings.online_eval_sample_percent
    }
    session_config {
      session_timeout_minutes = 15
    }
  }

  lifecycle {
    precondition {
      condition     = length(local.online.builtin) + length(local.online.custom) <= 10
      error_message = "An online evaluation configuration takes at most 10 evaluators."
    }
    precondition {
      condition     = local.settings.online_eval_sample_percent > 0 && local.settings.online_eval_sample_percent <= 100
      error_message = "online_eval_sample_percent must be above 0 and at most 100."
    }
  }

  depends_on = [aws_iam_role_policy.evaluations]
}
