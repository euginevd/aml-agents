# Run grants (decision 0049): one item per agent per round, written by the workflow and read by the Gateway's
# Lambda target. Expired items go by TTL.
resource "aws_dynamodb_table" "grants" {
  name         = "${local.name}-run-grants"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "grant_id"

  attribute {
    name = "grant_id"
    type = "S"
  }

  ttl {
    attribute_name = "ttl"
    enabled        = true
  }

  point_in_time_recovery {
    enabled = true
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = local.kms_key_arn
  }

  deletion_protection_enabled = var.environment == "prod"
}
