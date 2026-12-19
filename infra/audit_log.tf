# Tool-call audit lines (every call, refusal and alarm, masked) are copied from the tools and step log groups to the
# audit bucket under audit-log/, where the seven-year lock keeps them (spec Assurance 6, decision 0061).

locals {
  audited_log_groups = merge(
    { tools = aws_cloudwatch_log_group.this["tools"].name },
    { for s in local.steps : "step-${s}" => aws_cloudwatch_log_group.this["step-${s}"].name },
  )
}

resource "aws_iam_role" "audit_delivery" {
  name = "${local.name}-audit-delivery"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "firehose.amazonaws.com" }, Action = "sts:AssumeRole", Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } } }]
  })
}

resource "aws_iam_role_policy" "audit_delivery" {
  name = "write-audit-log"
  role = aws_iam_role.audit_delivery.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:PutObject", "s3:AbortMultipartUpload", "s3:GetBucketLocation", "s3:ListBucket"], Resource = [aws_s3_bucket.this["audit"].arn, "${aws_s3_bucket.this["audit"].arn}/audit-log/*"] },
      { Effect = "Allow", Action = ["kms:GenerateDataKey", "kms:Decrypt"], Resource = local.kms_key_arn },
    ]
  })
}

resource "aws_kinesis_firehose_delivery_stream" "audit" {
  name        = "${local.name}-audit-log"
  destination = "extended_s3"

  server_side_encryption {
    enabled  = true
    key_type = "CUSTOMER_MANAGED_CMK"
    key_arn  = local.kms_key_arn
  }

  extended_s3_configuration {
    role_arn            = aws_iam_role.audit_delivery.arn
    bucket_arn          = aws_s3_bucket.this["audit"].arn
    prefix              = "audit-log/!{timestamp:yyyy/MM/dd}/"
    error_output_prefix = "audit-log-errors/!{firehose:error-output-type}/!{timestamp:yyyy/MM/dd}/"
    kms_key_arn         = local.kms_key_arn
    buffering_interval  = 300
    buffering_size      = 64
    compression_format  = "GZIP"
  }
}

resource "aws_iam_role" "logs_to_firehose" {
  name = "${local.name}-logs-to-firehose"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "logs.amazonaws.com" }, Action = "sts:AssumeRole", Condition = { StringLike = { "aws:SourceArn" = "arn:aws:logs:${var.region}:${local.account_id}:*" } } }]
  })
}

resource "aws_iam_role_policy" "logs_to_firehose" {
  name = "put-audit-records"
  role = aws_iam_role.logs_to_firehose.name
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = ["firehose:PutRecord", "firehose:PutRecordBatch"], Resource = aws_kinesis_firehose_delivery_stream.audit.arn }]
  })
}

# Only audit lines: the gateway writes each as JSON with a "tool" field.
resource "aws_cloudwatch_log_subscription_filter" "audit" {
  for_each        = local.audited_log_groups
  name            = "${local.name}-audit-${each.key}"
  log_group_name  = each.value
  filter_pattern  = "{ $.tool = * }"
  destination_arn = aws_kinesis_firehose_delivery_stream.audit.arn
  role_arn        = aws_iam_role.logs_to_firehose.arn
}
