# One repository per container: an image per agent for AgentCore Runtime, and Lambda images for the workflow steps,
# the tools behind the Gateway and (when stubs are on) the stub systems. ARM64, built and scanned in the pipeline,
# tagged with the commit and never overwritten.

locals {
  repositories = concat(
    [for a in local.agents : "agent-${a}"],
    ["workflow", "tools"],
    local.stubs ? ["stubs"] : [],
  )
}

resource "aws_ecr_repository" "this" {
  for_each             = toset(local.repositories)
  name                 = "${local.name}/${each.key}"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration {
    scan_on_push = true
  }
  encryption_configuration {
    encryption_type = "KMS"
    kms_key         = local.kms_key_arn
  }
}

resource "aws_ecr_lifecycle_policy" "this" {
  for_each   = aws_ecr_repository.this
  repository = each.value.name
  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Keep the last 50 releases"
      selection    = { tagStatus = "any", countType = "imageCountMoreThan", countNumber = 50 }
      action       = { type = "expire" }
    }]
  })
}

# Melbourne copies of every image (decision 0042). Registry-wide: the account is this app's alone.
resource "aws_ecr_replication_configuration" "melbourne" {
  replication_configuration {
    rule {
      destination {
        region      = "ap-southeast-4"
        registry_id = local.account_id
      }
      repository_filter {
        filter      = "${local.name}/"
        filter_type = "PREFIX_MATCH"
      }
    }
  }
}
