locals {
  settings = merge(yamldecode(file("${path.module}/settings/${var.environment}.yaml")), var.deploy_flags)

  app    = "amla"
  name   = "${local.app}-${var.environment}"
  syd    = "syd"
  mel    = "mel"
  agents = ["triage", "diligence", "transactions", "screening", "drafter", "checker"]

  # Deploy flags (decision 0031). Each environment's settings file sets them.
  stubs      = local.settings.stubs
  sandbox    = local.settings.sandbox
  standalone = local.settings.standalone

  mandatory_tags = ["app-code", "environment", "owner", "cost-centre", "data-classification", "criticality"]
  tags           = merge(var.tags, { commit = var.commit }, var.setup == "" ? {} : { setup-hash = jsondecode(var.setup).released })

  account_id = data.aws_caller_identity.this.account_id
}

data "aws_caller_identity" "this" {}

# The six mandatory tags (landing-zones docs/standards/tagging.md, decision 0071), checked before anything is planned.
# repo, commit and setup-hash ride along for traceability but aren't mandatory.
check "mandatory_tags" {
  assert {
    condition     = alltrue([for t in local.mandatory_tags : contains(keys(local.tags), t)])
    error_message = "TAGS_JSON must hold all six mandatory tags: ${join(", ", local.mandatory_tags)}."
  }
}

resource "terraform_data" "guards" {
  input = local.name
  lifecycle {
    # Decision 0034: no Cognito in a landing zone account, no stubs in prod.
    precondition {
      condition     = !(local.sandbox && var.environment != "sbx")
      error_message = "The sandbox flag is only for a standalone sandbox account, never a landing zone account."
    }
    precondition {
      condition     = !(local.stubs && var.environment == "prod")
      error_message = "Stubs are blocked in prod."
    }
    precondition {
      condition     = !(local.standalone && var.environment != "sbx")
      error_message = "standalone stands in for the landing zone in the sandbox only (decision 0040)."
    }
    precondition {
      condition     = var.environment == "sbx" || (var.vpc_id != "" && length(var.subnet_ids) >= 2)
      error_message = "VPC_ID and SUBNET_IDS_JSON (two zones) are vended in every landing zone account."
    }
    precondition {
      condition     = var.tags["environment"] == var.environment
      error_message = "TAGS_JSON's environment tag must match the environment being deployed."
    }
  }
}
