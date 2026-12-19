# The policy knowledge base (decision 0015): the AML program, typology guides and AUSTRAC guidance from knowledge/,
# and nothing else. The pipeline publishes the files to the artefacts bucket and syncs the data source; nothing
# writes to it at run time. Vectors live in S3 Vectors on the vended key.

locals {
  knowledge_files = [for f in fileset("${path.module}/../knowledge", "**/*.md") : f if f != "README.md"]
  embedding_model = "amazon.titan-embed-text-v2:0"
}

resource "aws_s3_object" "knowledge" {
  for_each     = toset(local.knowledge_files)
  bucket       = aws_s3_bucket.this["artefacts"].id
  key          = "knowledge/${each.key}"
  source       = "${path.module}/../knowledge/${each.key}"
  source_hash  = filemd5("${path.module}/../knowledge/${each.key}")
  content_type = "text/markdown"
}

resource "aws_s3vectors_vector_bucket" "knowledge" {
  vector_bucket_name = "${local.name}-knowledge"
  encryption_configuration {
    sse_type    = "aws:kms"
    kms_key_arn = local.kms_key_arn
  }
}

resource "aws_s3vectors_index" "knowledge" {
  index_name         = "policy"
  vector_bucket_name = aws_s3vectors_vector_bucket.knowledge.vector_bucket_name
  data_type          = "float32"
  dimension          = 1024
  distance_metric    = "cosine"
}

resource "aws_iam_role" "knowledge" {
  name = "${local.name}-knowledge"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "bedrock.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = local.account_id } }
    }]
  })
}

resource "aws_iam_role_policy" "knowledge" {
  name = "knowledge"
  role = aws_iam_role.knowledge.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Sources", Effect = "Allow", Action = ["s3:GetObject"], Resource = "${aws_s3_bucket.this["artefacts"].arn}/knowledge/*" },
      { Sid = "List", Effect = "Allow", Action = ["s3:ListBucket"], Resource = aws_s3_bucket.this["artefacts"].arn, Condition = { StringLike = { "s3:prefix" = ["knowledge/*"] } } },
      { Sid = "Embed", Effect = "Allow", Action = ["bedrock:InvokeModel"], Resource = "arn:aws:bedrock:${var.region}::foundation-model/${local.embedding_model}" },
      { Sid = "Vectors", Effect = "Allow", Action = ["s3vectors:PutVectors", "s3vectors:GetVectors", "s3vectors:DeleteVectors", "s3vectors:QueryVectors", "s3vectors:GetIndex"], Resource = aws_s3vectors_index.knowledge.index_arn },
      { Sid = "Key", Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = local.kms_key_arn },
    ]
  })
}

resource "aws_bedrockagent_knowledge_base" "policy" {
  name        = "${local.name}-policy"
  description = "AML program, typology guides and AUSTRAC guidance only; no customer data"
  role_arn    = aws_iam_role.knowledge.arn

  knowledge_base_configuration {
    type = "VECTOR"
    vector_knowledge_base_configuration {
      embedding_model_arn = "arn:aws:bedrock:${var.region}::foundation-model/${local.embedding_model}"
    }
  }

  storage_configuration {
    type = "S3_VECTORS"
    s3_vectors_configuration {
      index_arn = aws_s3vectors_index.knowledge.index_arn
    }
  }

  depends_on = [aws_iam_role_policy.knowledge]
}

resource "aws_bedrockagent_data_source" "knowledge" {
  name              = "knowledge"
  knowledge_base_id = aws_bedrockagent_knowledge_base.policy.id
  data_source_configuration {
    type = "S3"
    s3_configuration {
      bucket_arn         = aws_s3_bucket.this["artefacts"].arn
      inclusion_prefixes = ["knowledge/"]
    }
  }
  server_side_encryption_configuration {
    kms_key_arn = local.kms_key_arn
  }
}
