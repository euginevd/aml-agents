module "vended" {
  source     = "./modules/vended"
  name       = local.name
  standalone = local.standalone
  account_id = local.account_id
  region     = var.region
  gateway_id = var.gateway_id
  memory_id  = var.memory_id

  policy_engine_id = var.policy_engine_id

  permissions_boundary_arn = var.permissions_boundary_arn
}

locals {
  kms_key_arn = module.vended.kms_key_arn
}

# The provider has no data source for AgentCore gateways or memories, so the pipeline looks their IDs up by name
# with the AWS CLI before plan (decision 0060). These checks make sure it did, and that the profile exists.
resource "terraform_data" "vended_ids" {
  count = local.standalone ? 0 : 1
  input = { gateway = var.gateway_id, memory = var.memory_id, boundary = var.permissions_boundary_arn }
  lifecycle {
    precondition {
      condition     = can(regex("^[a-z0-9-]+$", var.gateway_id))
      error_message = "gateway_id is empty: the pipeline looks up ${module.vended.names.gateway} by name before plan."
    }
    precondition {
      condition     = can(regex("^[A-Za-z0-9_-]+$", var.memory_id))
      error_message = "memory_id is empty: the pipeline looks up ${module.vended.names.memory} by name before plan."
    }
    precondition {
      condition     = var.environment != "prod" || var.policy_engine_id != ""
      error_message = "prod needs the Gateway's policy engine (amla_prod_syd_tools_policy): without it only the tools Lambda checks Cedar, so prod won't plan (decision 0081)."
    }
    precondition {
      condition     = var.policy_engine_id == "" || can(regex("^[A-Za-z][A-Za-z0-9_]*-[a-z0-9_]{10}$", var.policy_engine_id))
      error_message = "policy_engine_id isn't a policy engine ID: the pipeline looks up amla_<env>_syd_tools_policy by name."
    }
    precondition {
      condition     = can(regex("^arn:aws:iam::[0-9]{12}:policy/${local.name}-boundary$", var.permissions_boundary_arn))
      error_message = "permissions_boundary_arn is empty or not ${local.name}-boundary: the pipeline passes PERMISSIONS_BOUNDARY_ARN."
    }
    precondition {
      condition     = module.vended.profile_found
      error_message = "The vended inference profile ${module.vended.names.profile} wasn't found."
    }
  }
}
