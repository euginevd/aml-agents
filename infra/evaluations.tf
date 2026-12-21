# Online evaluation (decision 0074): AgentCore Evaluations scores a sample of the six runtimes' traces after deploy,
# with AWS's built-in judges and our tipping-off judge, so drift shows up between releases. The deploy gate
# (`just eval`) is unchanged. Which judges is evals/online/evaluators.yaml; sampling and on/off are per environment.
# One configuration per judge model, over the runtimes that model judges, so no agent is judged by its own model
# (decision 0093): Sonnet judges the Checker, Opus the other five.

locals {
  online       = yamldecode(file("${path.module}/../evals/online/evaluators.yaml"))
  judge_models = toset(values(local.online.judges))
  judged_by    = { for m in local.judge_models : m => [for a in local.agents : a if local.online.judges[a] == m] }
  custom_judges = merge([for m in local.judge_models : {
    for k, v in local.online.custom : "${k}_${m}" => merge(v, { judge = m })
  }]...)
}

check "no_agent_judged_by_its_own_model" {
  assert {
    condition     = alltrue([for a in local.agents : lookup(local.online.judges, a, "") != "" && lookup(local.online.judges, a, "") != local.agent_config[a].model.family])
    error_message = "Every agent needs a judge in evals/online/evaluators.yaml, on a different model from its own."
  }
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

# Read the traces, write the scores, and call the judges' own profiles in Australia only.
resource "aws_iam_role_policy" "evaluations" {
  name = "evaluations"
  role = module.role["evaluations"].name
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
        Resource = concat([for m in local.judge_models : aws_bedrock_inference_profile.own[m].arn], [
          "arn:aws:bedrock:ap-southeast-2::foundation-model/*",
          "arn:aws:bedrock:ap-southeast-4::foundation-model/*",
        ])
      },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = local.kms_key_arn },
    ]
  })
}

resource "aws_bedrockagentcore_evaluator" "custom" {
  for_each       = local.custom_judges
  evaluator_name = replace("${local.name}_${each.key}", "-", "_")
  description    = "${each.value.description}; judged by ${each.value.judge}"
  level          = each.value.level
  kms_key_arn    = local.kms_key_arn

  evaluator_config {
    llm_as_a_judge {
      instructions = file("${path.module}/../evals/online/${each.value.instructions_file}")
      model_config {
        bedrock_evaluator_model_config {
          model_id = aws_bedrock_inference_profile.own[each.value.judge].arn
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
  for_each                      = local.judged_by
  online_evaluation_config_name = replace("${local.name}_${each.key}_judged", "-", "_")
  description                   = "Scores a sample of the live traces of ${join(", ", each.value)}, judged by ${each.key} (decisions 0074, 0093)"
  evaluation_execution_role_arn = module.role["evaluations"].arn
  enable_on_create              = local.settings.online_evals

  data_source_config {
    cloudwatch_logs {
      log_group_names = [for a in each.value : aws_cloudwatch_log_group.this["agent-${a}"].name]
      service_names   = [for a in each.value : "${aws_bedrockagentcore_agent_runtime.agent[a].agent_runtime_name}.DEFAULT"]
    }
  }

  dynamic "evaluator" {
    for_each = toset(concat(local.online.builtin, [for k, e in aws_bedrockagentcore_evaluator.custom : e.evaluator_id if local.custom_judges[k].judge == each.key]))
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
