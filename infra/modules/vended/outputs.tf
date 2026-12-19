output "names" {
  description = "The vended names, for anything that refers to them by name."
  value       = local.names
}

output "agent_role_arns" {
  value = var.standalone ? { for k, r in aws_iam_role.agent : k => r.arn } : { for k, r in data.aws_iam_role.agent : k => r.arn }
}

output "agent_role_names" {
  value = local.names.roles
}

output "workload_identities" {
  value = local.names.identities
}

output "kms_key_arn" {
  value = var.standalone ? aws_kms_key.workload[0].arn : data.aws_kms_alias.workload[0].target_key_arn
}

output "inference_profile_arn" {
  value = var.standalone ? aws_bedrock_inference_profile.app[0].arn : try(local.vended_profile.inference_profile_arn, "")
}

output "gateway_id" {
  value = var.standalone ? aws_bedrockagentcore_gateway.tools[0].gateway_id : var.gateway_id
}

output "gateway_arn" {
  value = var.standalone ? aws_bedrockagentcore_gateway.tools[0].gateway_arn : "arn:aws:bedrock-agentcore:${var.region}:${var.account_id}:gateway/${var.gateway_id}"
}

output "policy_engine_id" {
  description = "The policy engine on the gateway, or empty until the landing zone vends one (decision 0073)."
  value       = var.standalone ? aws_bedrockagentcore_policy_engine.tools[0].policy_engine_id : var.policy_engine_id
}

output "gateway_url" {
  description = "The MCP endpoint the investigators call (AML_GATEWAY_URL)."
  value       = var.standalone ? aws_bedrockagentcore_gateway.tools[0].gateway_url : "https://${var.gateway_id}.gateway.bedrock-agentcore.${var.region}.amazonaws.com/mcp"
}

output "gateway_role_name" {
  value = "${var.name}-agent-gateway"
}

output "memory_id" {
  value = var.standalone ? aws_bedrockagentcore_memory.this[0].id : var.memory_id
}

output "profile_found" {
  value = var.standalone || local.vended_profile != null
}

output "stand_ins" {
  description = "What this module built in place of the landing zone. Empty outside the sandbox."
  value = {
    roles      = [for r in aws_iam_role.agent : r.name]
    gateway    = [for g in aws_bedrockagentcore_gateway.tools : g.name]
    engine     = [for e in aws_bedrockagentcore_policy_engine.tools : e.name]
    memory     = [for m in aws_bedrockagentcore_memory.this : m.name]
    profile    = [for p in aws_bedrock_inference_profile.app : p.name]
    kms_alias  = [for a in aws_kms_alias.workload : a.name]
    identities = [for i in aws_bedrockagentcore_workload_identity.agent : i.name]
  }
}

output "lookups" {
  description = "How many vended pieces were looked up rather than built."
  value       = length(data.aws_iam_role.agent) + length(data.aws_kms_alias.workload) + length(data.aws_bedrock_inference_profiles.app)
}
