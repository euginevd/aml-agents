variable "name" {
  description = "amla-<env>"
  type        = string
}

variable "standalone" {
  type = bool
}

variable "account_id" {
  type = string
}

variable "region" {
  type = string
}

variable "permissions_boundary_arn" {
  type    = string
  default = ""
}

variable "gateway_id" {
  type    = string
  default = ""
}

variable "policy_engine_id" {
  type    = string
  default = ""
}

variable "memory_id" {
  type    = string
  default = ""
}

variable "model_profile" {
  description = "The system profile the stand-in copies, as the landing zone does."
  type        = string
  default     = "au.anthropic.claude-sonnet-5-5-v1:0"
}
