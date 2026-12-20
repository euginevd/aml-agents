# Everything here comes from the landing zone's GitHub environment variables (decision 0040), set by the pipeline as
# TF_VAR_*. Nothing is committed per environment except the settings file, which holds no secrets.

variable "environment" {
  description = "dev, test or prod (the GitHub environment), or sbx for the parked sandbox."
  type        = string
  validation {
    condition     = contains(["sbx", "dev", "test", "prod"], var.environment)
    error_message = "environment must be sbx, dev, test or prod."
  }
}

variable "region" {
  description = "AWS_REGION. The landing zone vends Sydney only."
  type        = string
  default     = "ap-southeast-2"
  validation {
    condition     = var.region == "ap-southeast-2"
    error_message = "The app runs in Sydney (ap-southeast-2); Melbourne holds copies only."
  }
}

variable "tags" {
  description = "TAGS_JSON: the request's tags, the backup tier and repo. The pipeline adds commit."
  type        = map(string)
}

variable "commit" {
  description = "The Git SHA being deployed (GITHUB_SHA); 'local' outside the pipeline."
  type        = string
  default     = "local"
  validation {
    condition     = var.commit == "local" || can(regex("^[0-9a-f]{40}$", var.commit))
    error_message = "commit must be a 40-character Git SHA, or 'local'."
  }
}

variable "vpc_id" {
  description = "VPC_ID: the vended private VPC. Empty only in the sandbox, which has none."
  type        = string
  default     = ""
}

variable "subnet_ids" {
  description = "SUBNET_IDS_JSON: the vended private subnets, two zones."
  type        = list(string)
  default     = []
}

variable "permissions_boundary_arn" {
  description = "PERMISSIONS_BOUNDARY_ARN: the vended boundary every app role carries (decision 0080). Unused with standalone on."
  type        = string
  default     = ""
}

variable "gateway_id" {
  description = "The vended AgentCore Gateway's ID, looked up by name (amla-<env>-syd-tools) in the pipeline. Unused with standalone on."
  type        = string
  default     = ""
}

variable "memory_id" {
  description = "The vended AgentCore Memory's ID, looked up by name (amla_<env>_syd_memory) in the pipeline. Unused with standalone on."
  type        = string
  default     = ""
}

variable "policy_engine_id" {
  description = "The policy engine the landing zone attaches to the gateway, looked up by name (amla_<env>_syd_tools_policy) in the pipeline. Empty until it's vended (decision 0073); unused with standalone on."
  type        = string
  default     = ""
}

variable "image_tag" {
  description = "Tag of the images to run: the commit SHA the pipeline built and pushed."
  type        = string
  default     = "local"
}

variable "deploy_flags" {
  description = "Overrides for the settings file's deploy flags (stubs, sandbox, standalone). The guards still apply."
  type        = map(bool)
  default     = {}
}

variable "setup" {
  description = "The release's setup stamp from scripts/setup_hash.py --stamp: the released setup hash, the config digest and the limits (decision 0087). Empty outside the pipeline, which turns the drift check off."
  type        = string
  default     = ""
  validation {
    condition     = var.setup == "" || can(regex("^[0-9a-f]{64}$", jsondecode(var.setup).released))
    error_message = "setup must be the JSON stamp from scripts/setup_hash.py --stamp."
  }
}
