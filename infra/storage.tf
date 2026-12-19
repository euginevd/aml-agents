# Buckets the app owns. The vended KMS key encrypts everything in Sydney; Melbourne copies use a key of their own,
# since the landing zone vends Sydney only (decision 0042).
#
# audit:     every run's documents (plan, findings, drafts, verdicts, package, decision) and the tool-call audit
#            lines. Object lock for seven years (decision 0027). AML_RUN_BUCKET points here.
# artefacts: what the pipeline publishes per release (prompts, flags, the knowledge sources).
# Both are replicated to Melbourne.

locals {
  buckets = {
    audit     = "${local.name}-audit-${local.syd}-${local.account_id}"
    artefacts = "${local.name}-artefacts-${local.syd}-${local.account_id}"
  }
  replicas = {
    audit     = "${local.name}-audit-${local.mel}-${local.account_id}"
    artefacts = "${local.name}-artefacts-${local.mel}-${local.account_id}"
  }
  lock_days = local.settings.audit_retention_years * 365
}

# Sydney ----------------------------------------------------------------------------------------------------------
resource "aws_s3_bucket" "this" {
  for_each            = local.buckets
  bucket              = each.value
  object_lock_enabled = each.key == "audit"
}

resource "aws_s3_bucket_public_access_block" "this" {
  for_each                = aws_s3_bucket.this
  bucket                  = each.value.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_versioning" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  rule {
    bucket_key_enabled = true
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = local.kms_key_arn
    }
  }
}

resource "aws_s3_bucket_object_lock_configuration" "audit" {
  bucket = aws_s3_bucket.this["audit"].id
  rule {
    default_retention {
      mode = local.settings.audit_lock_mode
      days = local.lock_days
    }
  }
  depends_on = [aws_s3_bucket_versioning.this]
}

resource "aws_s3_bucket_policy" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  policy   = data.aws_iam_policy_document.tls_only[each.key].json
}

data "aws_iam_policy_document" "tls_only" {
  for_each = local.buckets
  statement {
    sid       = "TlsOnly"
    effect    = "Deny"
    actions   = ["s3:*"]
    resources = ["arn:aws:s3:::${each.value}", "arn:aws:s3:::${each.value}/*"]
    principals {
      type        = "*"
      identifiers = ["*"]
    }
    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
}

# Melbourne -------------------------------------------------------------------------------------------------------
resource "aws_kms_key" "melbourne" {
  provider            = aws.melbourne
  description         = "${local.name} Melbourne copies"
  enable_key_rotation = true
}

resource "aws_kms_alias" "melbourne" {
  provider      = aws.melbourne
  name          = "alias/${local.name}-${local.mel}"
  target_key_id = aws_kms_key.melbourne.key_id
}

resource "aws_s3_bucket" "replica" {
  for_each            = local.replicas
  provider            = aws.melbourne
  bucket              = each.value
  object_lock_enabled = each.key == "audit"
}

resource "aws_s3_bucket_public_access_block" "replica" {
  for_each                = aws_s3_bucket.replica
  provider                = aws.melbourne
  bucket                  = each.value.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "replica" {
  for_each = aws_s3_bucket.replica
  provider = aws.melbourne
  bucket   = each.value.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_versioning" "replica" {
  for_each = aws_s3_bucket.replica
  provider = aws.melbourne
  bucket   = each.value.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "replica" {
  for_each = aws_s3_bucket.replica
  provider = aws.melbourne
  bucket   = each.value.id
  rule {
    bucket_key_enabled = true
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.melbourne.arn
    }
  }
}

resource "aws_s3_bucket_object_lock_configuration" "replica_audit" {
  provider = aws.melbourne
  bucket   = aws_s3_bucket.replica["audit"].id
  rule {
    default_retention {
      mode = local.settings.audit_lock_mode
      days = local.lock_days
    }
  }
  depends_on = [aws_s3_bucket_versioning.replica]
}

# Replication -----------------------------------------------------------------------------------------------------
resource "aws_iam_role" "replication" {
  name = "${local.name}-s3-replication"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "s3.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } }
    }]
  })
}

resource "aws_iam_role_policy" "replication" {
  name = "replicate-to-melbourne"
  role = aws_iam_role.replication.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetReplicationConfiguration", "s3:ListBucket"]
        Resource = [for b in aws_s3_bucket.this : b.arn]
      },
      {
        Effect   = "Allow"
        Action   = ["s3:GetObjectVersionForReplication", "s3:GetObjectVersionAcl", "s3:GetObjectVersionTagging", "s3:GetObjectRetention", "s3:GetObjectLegalHold"]
        Resource = [for b in aws_s3_bucket.this : "${b.arn}/*"]
      },
      {
        Effect   = "Allow"
        Action   = ["s3:ReplicateObject", "s3:ReplicateDelete", "s3:ReplicateTags", "s3:ObjectOwnerOverrideToBucketOwner"]
        Resource = [for b in aws_s3_bucket.replica : "${b.arn}/*"]
      },
      {
        Effect   = "Allow"
        Action   = ["kms:Decrypt"]
        Resource = [local.kms_key_arn]
      },
      {
        Effect   = "Allow"
        Action   = ["kms:Encrypt", "kms:GenerateDataKey"]
        Resource = [aws_kms_key.melbourne.arn]
      },
    ]
  })
}

resource "aws_s3_bucket_replication_configuration" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  role     = aws_iam_role.replication.arn
  rule {
    id     = "to-melbourne"
    status = "Enabled"
    filter {}
    delete_marker_replication {
      status = "Disabled"
    }
    source_selection_criteria {
      sse_kms_encrypted_objects {
        status = "Enabled"
      }
    }
    destination {
      bucket        = aws_s3_bucket.replica[each.key].arn
      storage_class = "STANDARD_IA"
      encryption_configuration {
        replica_kms_key_id = aws_kms_key.melbourne.arn
      }
      # Replication Time Control keeps copies inside the one-hour RPO (decision 0042).
      replication_time {
        status = "Enabled"
        time {
          minutes = 15
        }
      }
      metrics {
        status = "Enabled"
        event_threshold {
          minutes = 15
        }
      }
    }
  }
  depends_on = [aws_s3_bucket_versioning.this, aws_s3_bucket_versioning.replica]
}

# What the pipeline publishes each release, kept with the release's commit in its tags.
resource "aws_s3_object" "prompt" {
  for_each     = toset(local.agents)
  bucket       = aws_s3_bucket.this["artefacts"].id
  key          = "prompts/${each.key}/prompt.md"
  source       = "${path.module}/../app/agents/${each.key}/prompt.md"
  source_hash  = filemd5("${path.module}/../app/agents/${each.key}/prompt.md")
  content_type = "text/markdown"
}

resource "aws_s3_object" "flags" {
  bucket       = aws_s3_bucket.this["artefacts"].id
  key          = "flags/${var.environment}.json"
  content      = local.flags_document
  content_type = "application/json"
}
