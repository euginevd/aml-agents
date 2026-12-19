output "buckets" {
  value = { for k, b in aws_s3_bucket.this : k => b.bucket }
}

output "melbourne_buckets" {
  value = { for k, b in aws_s3_bucket.replica : k => b.bucket }
}

output "repositories" {
  value = { for k, r in aws_ecr_repository.this : k => r.repository_url }
}

output "grant_table" {
  value = aws_dynamodb_table.grants.name
}

output "appconfig" {
  description = "Where the step Lambdas read flags: AML_APPCONFIG_APP, _ENV and _PROFILE."
  value = {
    app     = aws_appconfig_application.this.name
    env     = aws_appconfig_environment.this.name
    profile = aws_appconfig_configuration_profile.flags.name
  }
}

output "prompts" {
  description = "Prompt Management IDs per agent. The deploy script cuts a numbered version of each after apply."
  value       = { for k, p in aws_bedrockagent_prompt.agent : k => p.id }
}

output "knowledge" {
  description = "The policy knowledge base and its S3 data source. The deploy script starts an ingestion job after apply."
  value = {
    knowledge_base_id = aws_bedrockagent_knowledge_base.policy.id
    data_source_id    = aws_bedrockagent_data_source.knowledge.data_source_id
  }
}
