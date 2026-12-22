# One dashboard per environment and the alarms in spec Operations 2. Signals come from embedded-metric lines the
# steps write (namespace aml-agents), the tools Lambda's audit lines, Bedrock's guardrail metrics and Step
# Functions. Alarms go to one topic; in prod its subscribers include on-call.

locals {
  ns            = "aml-agents"
  dim           = { environment = var.environment }
  tokens_cap    = jsondecode(local.flags_document).values.tokens_per_alert.value
  alarm_actions = [aws_sns_topic.alarms.arn]
}

resource "aws_sns_topic" "alarms" {
  name              = "${local.name}-alarms"
  kms_master_key_id = local.kms_key_arn
}

resource "aws_sns_topic_subscription" "alarms" {
  for_each  = toset(local.settings.alarm_emails)
  topic_arn = aws_sns_topic.alarms.arn
  protocol  = "email"
  endpoint  = each.value
}

# Tool denials: every refusal the gateway audits carries "alarm": true (Security 1).
# The account holds one environment, so this metric needs no dimension.
resource "aws_cloudwatch_log_metric_filter" "tool_denials" {
  for_each       = local.audited_log_groups
  name           = "${local.name}-tool-denials-${each.key}"
  log_group_name = aws_cloudwatch_log_group.this[each.key].name
  pattern        = "{ $.alarm IS TRUE }"
  metric_transformation {
    name      = "ToolDenials"
    namespace = local.ns
    value     = "1"
    unit      = "Count"
  }
}

# Alarms -----------------------------------------------------------------------------------------------------------
resource "aws_cloudwatch_metric_alarm" "waiting" {
  alarm_name          = "${local.name}-alert-waiting-over-15-minutes"
  alarm_description   = "An alert took more than 15 minutes to reach its analyst. Runbook: docs/runbooks/replay-alerts.md"
  namespace           = local.ns
  metric_name         = "SecondsToAnalyst"
  dimensions          = local.dim
  statistic           = "Maximum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 900
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
  ok_actions          = local.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "stuck_runs" {
  alarm_name          = "${local.name}-workflow-failures"
  alarm_description   = "Workflow runs failed or timed out: alerts may not have reached an analyst. Runbook: docs/runbooks/replay-alerts.md"
  namespace           = "AWS/States"
  metric_name         = "ExecutionsFailed"
  dimensions          = { StateMachineArn = aws_sfn_state_machine.workflow.arn }
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "not_ready" {
  alarm_name          = "${local.name}-incomplete-runs-over-5-percent"
  alarm_description   = "More than 5% of alerts in the last hour reached the analyst incomplete, failed or manual."
  comparison_operator = "GreaterThanThreshold"
  threshold           = 5
  evaluation_periods  = 1
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions

  metric_query {
    id          = "rate"
    expression  = "IF(ready + notready > 0, 100 * notready / (ready + notready), 0)"
    label       = "Not ready (%)"
    return_data = true
  }
  metric_query {
    id = "ready"
    metric {
      namespace   = local.ns
      metric_name = "AlertsReady"
      dimensions  = local.dim
      stat        = "Sum"
      period      = 3600
    }
  }
  metric_query {
    id = "notready"
    metric {
      namespace   = local.ns
      metric_name = "AlertsNotReady"
      dimensions  = local.dim
      stat        = "Sum"
      period      = 3600
    }
  }
}

resource "aws_cloudwatch_metric_alarm" "tool_denials" {
  alarm_name          = "${local.name}-tool-denials"
  alarm_description   = "An agent tried to reach outside its alert or its role. Runbook: docs/runbooks/suspected-prompt-injection.md"
  namespace           = local.ns
  metric_name         = "ToolDenials"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

# Setup drift (decision 0087): the workflow recomputes the setup hash on every run from its stamp and the limits
# AppConfig serves, and counts a mismatch with the release record's hash.
resource "aws_cloudwatch_metric_alarm" "setup_drift" {
  alarm_name          = "${local.name}-setup-drift"
  alarm_description   = "The deployed setup hash doesn't match the one in the release record: a limit changed outside a release, or a component runs from another release. Runbook: docs/runbooks/roll-back.md"
  namespace           = local.ns
  metric_name         = "SetupDrift"
  dimensions          = local.dim
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "decision_refused" {
  alarm_name          = "${local.name}-decision-refused"
  alarm_description   = "A run was resumed with a decision that doesn't match its alert, analyst or draft, so nothing was acted on. Runbook: docs/runbooks/suspected-prompt-injection.md"
  namespace           = local.ns
  metric_name         = "DecisionsRefused"
  dimensions          = local.dim
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "guardrail_spike" {
  for_each            = aws_bedrock_guardrail.agent
  alarm_name          = "${local.name}-guardrail-spike-${each.key}"
  alarm_description   = "The ${each.key} guardrail is intervening more than usual. Runbook: docs/runbooks/suspected-prompt-injection.md"
  comparison_operator = "GreaterThanUpperThreshold"
  evaluation_periods  = 3
  threshold_metric_id = "band"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions

  metric_query {
    id          = "band"
    expression  = "ANOMALY_DETECTION_BAND(blocks, 3)"
    label       = "Expected range"
    return_data = true
  }
  metric_query {
    id          = "blocks"
    return_data = true
    metric {
      namespace   = "AWS/Bedrock/Guardrails"
      metric_name = "InvocationsIntervened"
      dimensions  = { GuardrailArn = each.value.guardrail_arn, GuardrailVersion = aws_bedrock_guardrail_version.agent[each.key].version }
      stat        = "Sum"
      period      = 900
    }
  }
}

resource "aws_cloudwatch_metric_alarm" "acceptance_drop" {
  alarm_name          = "${local.name}-acceptance-rate-drop"
  alarm_description   = "Analysts agree with the recommendation less often than usual (spec: a 10-point drop week on week). Tell the model owner."
  comparison_operator = "LessThanLowerThreshold"
  evaluation_periods  = 1
  threshold_metric_id = "band"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions

  metric_query {
    id          = "band"
    expression  = "ANOMALY_DETECTION_BAND(rate, 2)"
    return_data = true
  }
  metric_query {
    id          = "rate"
    expression  = "IF(decisions > 0, 100 * agreeing / decisions, 100)"
    label       = "Agreement (%)"
    return_data = true
  }
  metric_query {
    id = "decisions"
    metric {
      namespace   = local.ns
      metric_name = "Decisions"
      dimensions  = local.dim
      stat        = "Sum"
      period      = 86400
    }
  }
  metric_query {
    id = "agreeing"
    metric {
      namespace   = local.ns
      metric_name = "DecisionsAgreeing"
      dimensions  = local.dim
      stat        = "Sum"
      period      = 86400
    }
  }
}

resource "aws_cloudwatch_metric_alarm" "token_cap" {
  alarm_name          = "${local.name}-token-cap-hit"
  alarm_description   = "An alert hit its token cap (${local.tokens_cap} tokens)."
  namespace           = local.ns
  metric_name         = "TokenCapHits"
  dimensions          = local.dim
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "cost_per_alert" {
  alarm_name          = "${local.name}-cost-per-alert-over-budget"
  alarm_description   = "Average tokens per alert over the last hour are above budget."
  namespace           = local.ns
  metric_name         = "TokensPerAlert"
  dimensions          = local.dim
  statistic           = "Average"
  period              = 3600
  evaluation_periods  = 1
  threshold           = local.tokens_cap * 0.6
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "deadline" {
  alarm_name          = "${local.name}-smr-deadline-near"
  alarm_description   = "An alert without a decision is inside its SMR escalation threshold: 12 hours left on a 24-hour deadline, one business day on a 3-business-day one. Tell the analyst's team leader."
  namespace           = local.ns
  metric_name         = "AlertsNearDeadline"
  dimensions          = local.dim
  statistic           = "Maximum"
  period              = 3600
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = local.alarm_actions
}

# SMR deadline watch: hourly, from the workflow image --------------------------------------------------------------
resource "aws_iam_role_policy_attachment" "deadline_vpc" {
  role       = module.role["deadline"].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy" "deadline" {
  name = "deadline-watch"
  role = module.role["deadline"].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Runs", Effect = "Allow", Action = ["states:ListExecutions"], Resource = aws_sfn_state_machine.workflow.arn },
      { Sid = "Run", Effect = "Allow", Action = ["states:DescribeExecution"], Resource = "arn:aws:states:${var.region}:${local.account_id}:execution:${aws_sfn_state_machine.workflow.name}:*" },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt"], Resource = local.kms_key_arn },
      { Sid = "Logs", Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.this["deadline-watch"].arn}:*" },
    ]
  })
}

resource "aws_lambda_function" "deadline" {
  function_name = "${local.name}-deadline-watch"
  description   = "Counts alerts near their SMR deadline without a decision"
  role          = module.role["deadline"].arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.this["workflow"].repository_url}:${var.image_tag}"
  architectures = ["arm64"]
  timeout       = 120
  kms_key_arn   = local.kms_key_arn
  image_config {
    command = ["aml_workflow.deadline.handler"]
  }
  environment {
    variables = {
      AML_STATE_MACHINE_ARN = aws_sfn_state_machine.workflow.arn
      AML_ENVIRONMENT       = var.environment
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
    log_group  = aws_cloudwatch_log_group.this["deadline-watch"].name
  }
}

resource "aws_cloudwatch_event_rule" "deadline" {
  name                = "${local.name}-deadline-watch"
  description         = "Hourly SMR deadline watch"
  schedule_expression = "rate(1 hour)"
}

resource "aws_cloudwatch_event_target" "deadline" {
  rule = aws_cloudwatch_event_rule.deadline.name
  arn  = aws_lambda_function.deadline.arn
}

resource "aws_lambda_permission" "deadline" {
  statement_id  = "AllowSchedule"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.deadline.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.deadline.arn
}

# Tripwires (spec Operations 7.4, decision 0098): hourly, from the workflow image, with no model. The job reads
# metrics, costs and the online tipping-off results, and publishes an incident record to the alarms topic for each
# limit crossed. Its role can read and publish to that one topic, nothing else: it can't change the agents, flags or
# data, so a person takes the first move. It runs outside the VPC because it touches no bank data, only AWS APIs
# (Cost Explorer has no endpoint in the vended VPC), and that keeps network-interface rights off its role.
locals {
  tripwire_actions = {
    Metrics = ["cloudwatch:GetMetricData"]
    Costs   = ["ce:GetCostAndUsage"]
    Query   = ["logs:StartQuery"]
    Results = ["logs:GetQueryResults"]
    Flags   = ["appconfig:StartConfigurationSession", "appconfig:GetLatestConfiguration"]
    Page    = ["sns:Publish"]
    Key     = ["kms:Decrypt", "kms:GenerateDataKey"]
    Logs    = ["logs:CreateLogStream", "logs:PutLogEvents"]
  }
  eval_log_groups = [for c in aws_bedrockagentcore_online_evaluation_config.agents : try(one(one(c.output_config).cloudwatch_config).log_group_name, "/aws/bedrock-agentcore/evaluations/results/${c.online_evaluation_config_id}")]
}

resource "aws_iam_role_policy" "tripwire" {
  name = "tripwire-monitor"
  role = module.role["tripwire"].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      # GetMetricData, GetCostAndUsage and GetQueryResults can't be scoped to a resource.
      { Sid = "Metrics", Effect = "Allow", Action = local.tripwire_actions.Metrics, Resource = "*" },
      { Sid = "Costs", Effect = "Allow", Action = local.tripwire_actions.Costs, Resource = "*" },
      { Sid = "Query", Effect = "Allow", Action = local.tripwire_actions.Query, Resource = [for g in local.eval_log_groups : "arn:aws:logs:${var.region}:${local.account_id}:log-group:${g}:*"] },
      { Sid = "Results", Effect = "Allow", Action = local.tripwire_actions.Results, Resource = "*" },
      { Sid = "Flags", Effect = "Allow", Action = local.tripwire_actions.Flags, Resource = "arn:aws:appconfig:${var.region}:${local.account_id}:application/${aws_appconfig_application.this.id}/*" },
      { Sid = "Page", Effect = "Allow", Action = local.tripwire_actions.Page, Resource = aws_sns_topic.alarms.arn },
      { Sid = "Key", Effect = "Allow", Action = local.tripwire_actions.Key, Resource = local.kms_key_arn },
      { Sid = "Logs", Effect = "Allow", Action = local.tripwire_actions.Logs, Resource = "${aws_cloudwatch_log_group.this["tripwire-monitor"].arn}:*" },
    ]
  })
}

resource "aws_lambda_function" "tripwire" {
  #checkov:skip=CKV_AWS_117:Reads AWS APIs only, no bank data; outside the VPC so its role has no network-interface rights
  function_name = "${local.name}-tripwire-monitor"
  description   = "Checks the tripwires and pages on-call; no model, changes nothing"
  role          = module.role["tripwire"].arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.this["workflow"].repository_url}:${var.image_tag}"
  architectures = ["arm64"]
  timeout       = 180
  kms_key_arn   = local.kms_key_arn
  image_config {
    command = ["aml_workflow.metrics.tripwire_handler"]
  }
  environment {
    variables = {
      AML_ENVIRONMENT       = var.environment
      AML_ALARM_TOPIC_ARN   = aws_sns_topic.alarms.arn
      AML_GUARDRAILS        = jsonencode({ for a, g in aws_bedrock_guardrail.agent : a => { arn = g.guardrail_arn, version = aws_bedrock_guardrail_version.agent[a].version } })
      AML_EVAL_LOG_GROUPS   = jsonencode(local.eval_log_groups)
      AML_APPCONFIG_APP     = aws_appconfig_application.this.name
      AML_APPCONFIG_ENV     = aws_appconfig_environment.this.name
      AML_APPCONFIG_PROFILE = aws_appconfig_configuration_profile.flags.name
    }
  }
  # PassThrough: nothing upstream samples a trace, and Active would need X-Ray write rights on this role.
  tracing_config {
    mode = "PassThrough"
  }
  logging_config {
    log_format = "JSON"
    log_group  = aws_cloudwatch_log_group.this["tripwire-monitor"].name
  }
}

resource "aws_cloudwatch_event_rule" "tripwire" {
  name                = "${local.name}-tripwire-monitor"
  description         = "Hourly tripwire check"
  schedule_expression = "rate(1 hour)"
}

resource "aws_cloudwatch_event_target" "tripwire" {
  rule = aws_cloudwatch_event_rule.tripwire.name
  arn  = aws_lambda_function.tripwire.arn
}

resource "aws_lambda_permission" "tripwire" {
  statement_id  = "AllowSchedule"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.tripwire.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.tripwire.arn
}

# Dashboard --------------------------------------------------------------------------------------------------------
locals {
  widgets = [
    { title = "Alerts to analyst", metrics = [[local.ns, "AlertsReady", "environment", var.environment, { stat = "Sum", label = "Ready" }], [".", "AlertsNotReady", ".", ".", { stat = "Sum", label = "Incomplete or manual" }]] },
    { title = "Minutes to analyst (max)", metrics = [[{ expression = "m1/60", label = "Minutes" }], [local.ns, "SecondsToAnalyst", "environment", var.environment, { stat = "Maximum", id = "m1", visible = false }]] },
    { title = "Tool denials", metrics = [[local.ns, "ToolDenials", { stat = "Sum" }]] },
    { title = "Guardrail interventions", metrics = [for a, g in aws_bedrock_guardrail.agent : ["AWS/Bedrock/Guardrails", "InvocationsIntervened", "GuardrailArn", g.guardrail_arn, "GuardrailVersion", aws_bedrock_guardrail_version.agent[a].version, { stat = "Sum", label = a }]] },
    { title = "Analyst agreement", metrics = [[local.ns, "DecisionsAgreeing", "environment", var.environment, { stat = "Sum", label = "Agreeing" }], [".", "Decisions", ".", ".", { stat = "Sum", label = "Decisions" }], [".", "FastApprovals", ".", ".", { stat = "Sum", label = "Too fast to be a review" }]] },
    { title = "Tokens per alert", metrics = [[local.ns, "TokensPerAlert", "environment", var.environment, { stat = "Average", label = "Average" }], ["...", { stat = "Maximum", label = "Max" }]] },
    { title = "Alerts near SMR deadline", metrics = [[local.ns, "AlertsNearDeadline", "environment", var.environment, { stat = "Maximum" }], [".", "RunsWaiting", ".", ".", { stat = "Maximum" }]] },
    { title = "Workflow runs", metrics = [["AWS/States", "ExecutionsStarted", "StateMachineArn", aws_sfn_state_machine.workflow.arn, { stat = "Sum" }], [".", "ExecutionsFailed", ".", ".", { stat = "Sum" }], [".", "ExecutionsTimedOut", ".", ".", { stat = "Sum" }]] },
  ]
}

resource "aws_cloudwatch_dashboard" "this" {
  dashboard_name = local.name
  dashboard_body = jsonencode({
    widgets = [for i, w in local.widgets : {
      type   = "metric"
      x      = (i % 2) * 12
      y      = floor(i / 2) * 6
      width  = 12
      height = 6
      properties = {
        title   = w.title
        region  = var.region
        view    = "timeSeries"
        stacked = false
        period  = 300
        metrics = w.metrics
      }
    }]
  })
}

# Every Lambda here traces to X-Ray (spec Technology 9), which needs write access on its role. -------------------------
locals {
  lambda_roles = merge(
    { steps = module.role["steps"].name, tools = module.role["tools"].name, deadline = module.role["deadline"].name },
    local.stubs ? { stubs = module.role["stubs"].name } : {},
  )
}

resource "aws_iam_role_policy_attachment" "traces" {
  for_each   = local.lambda_roles
  role       = each.value
  policy_arn = "arn:aws:iam::aws:policy/AWSXRayDaemonWriteAccess"
}
