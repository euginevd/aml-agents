# Phase 8 operations: alarms for every signal in spec Operations 2, the dashboard, the deadline watch and the copy
# of tool-call audit lines to the locked audit bucket. Mocked providers only.

mock_provider "aws" {
  source = "./tests/mocks"
}

mock_provider "aws" {
  alias  = "melbourne"
  source = "./tests/mocks"
}

override_data {
  target = module.vended.data.aws_bedrock_inference_profiles.app[0]
  values = {
    inference_profile_summaries = [{
      inference_profile_name = "amla-prod-syd"
      inference_profile_arn  = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mockprod"
      inference_profile_id   = "mockprod"
      created_at             = "", description = "", status = "ACTIVE", type = "APPLICATION", updated_at = "", models = []
    }]
  }
}

variables {
  environment              = "prod"
  commit                   = "0123456789abcdef0123456789abcdef01234567"
  vpc_id                   = "vpc-0mock000000000001"
  subnet_ids               = ["subnet-0mock00000000000a", "subnet-0mock00000000000b"]
  gateway_id               = "amla-prod-syd-tools-abc123def4"
  permissions_boundary_arn = "arn:aws:iam::222222222222:policy/amla-prod-boundary"
  memory_id                = "amla_prod_syd_memory-AbC123dEf4"
  policy_engine_id         = "amla_prod_syd_tools_policy-abc123def4"
  tags = {
    app-code            = "amla", owner = "amla-owners", cost-centre = "cc-4521", environment = "prod"
    data-classification = "restricted", criticality = "important", repo = "amla"
  }
}

run "every_operations_signal_has_an_alarm" {
  command = apply

  assert {
    condition     = aws_cloudwatch_metric_alarm.waiting.threshold == 900 && aws_cloudwatch_metric_alarm.waiting.metric_name == "SecondsToAnalyst"
    error_message = "Any alert waiting more than 15 minutes raises an alarm."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.not_ready.threshold == 5
    error_message = "Incomplete or failed runs above 5% in an hour raise an alarm."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.tool_denials.threshold == 0 && aws_cloudwatch_metric_alarm.tool_denials.period == 60
    error_message = "Any tool denial raises an alarm within a minute."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.decision_refused.threshold == 0 && aws_cloudwatch_metric_alarm.decision_refused.metric_name == "DecisionsRefused"
    error_message = "A decision that doesn't match its run raises an alarm."
  }
  assert {
    condition     = length(aws_cloudwatch_metric_alarm.guardrail_spike) == 6
    error_message = "A guardrail spike alarm per agent."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.token_cap.metric_name == "TokenCapHits" && aws_cloudwatch_metric_alarm.cost_per_alert.metric_name == "TokensPerAlert"
    error_message = "Cost per alert and cap hits are watched."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.deadline.metric_name == "AlertsNearDeadline" && aws_cloudwatch_event_rule.deadline.schedule_expression == "rate(1 hour)"
    error_message = "The SMR deadline is watched hourly."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.acceptance_drop.comparison_operator == "LessThanLowerThreshold"
    error_message = "A drop in analyst agreement raises an alarm."
  }
  assert {
    condition     = aws_cloudwatch_metric_alarm.setup_drift.metric_name == "SetupDrift" && aws_cloudwatch_metric_alarm.setup_drift.threshold == 0 && contains(aws_cloudwatch_metric_alarm.setup_drift.alarm_actions, aws_sns_topic.alarms.arn)
    error_message = "Setup drift from the release record raises an alarm (decision 0087)."
  }
}

run "the_release_setup_is_stamped" {
  command = apply

  variables {
    setup = jsonencode({ released = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", config = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", limits = {} })
  }

  assert {
    condition     = jsondecode(aws_lambda_function.step["package"].environment[0].variables.AML_SETUP).released == "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    error_message = "The workflow carries the release's setup stamp, so it can check drift on every run."
  }
  assert {
    condition     = local.tags["setup-hash"] == "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    error_message = "Every resource is tagged with the released setup hash."
  }
}

run "prod_alarms_reach_on_call" {
  command = apply

  assert {
    condition     = contains(keys(aws_sns_topic_subscription.alarms), "aml-agents-oncall@bank.example.com")
    error_message = "Prod alarms page on-call (spec Platform 8)."
  }
  assert {
    condition     = alltrue([for a in [aws_cloudwatch_metric_alarm.waiting, aws_cloudwatch_metric_alarm.tool_denials, aws_cloudwatch_metric_alarm.deadline] : contains(a.alarm_actions, aws_sns_topic.alarms.arn)])
    error_message = "Alarms notify the topic."
  }
}

run "dashboard_and_audit_copy" {
  command = apply

  assert {
    condition     = length(jsondecode(aws_cloudwatch_dashboard.this.dashboard_body).widgets) == 8
    error_message = "One dashboard with every signal."
  }
  assert {
    condition     = length(aws_cloudwatch_log_subscription_filter.audit) == 12 && alltrue([for f in aws_cloudwatch_log_subscription_filter.audit : f.filter_pattern == "{ $.tool = * }"])
    error_message = "Audit lines from the tools and every step go to the audit bucket."
  }
  assert {
    condition     = startswith(one(aws_kinesis_firehose_delivery_stream.audit.extended_s3_configuration).prefix, "audit-log/")
    error_message = "Audit lines land under audit-log/ in the locked bucket."
  }
  assert {
    condition     = length(aws_cloudwatch_log_metric_filter.tool_denials) == 12
    error_message = "Denials are counted wherever the gateway audits."
  }
}

run "every_lambda_traces_and_sits_in_the_vended_subnets" {
  command = apply

  assert {
    condition     = toset(keys(aws_iam_role_policy_attachment.traces)) == toset(["steps", "tools", "deadline"])
    error_message = "Every Lambda role can write X-Ray traces (prod has no stubs)."
  }
  assert {
    condition     = one(aws_lambda_function.deadline.tracing_config).mode == "Active"
    error_message = "The deadline watch is traced."
  }
  assert {
    condition     = toset(one(aws_lambda_function.deadline.vpc_config).subnet_ids) == toset(var.subnet_ids)
    error_message = "The deadline watch runs in the vended subnets."
  }
}
