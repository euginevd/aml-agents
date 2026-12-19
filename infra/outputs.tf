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
  description = "What the Lambda extension needs: AML_APPCONFIG_APP, _ENV and _PROFILE."
  value = {
    app     = aws_appconfig_application.this.name
    env     = aws_appconfig_environment.this.name
    profile = aws_appconfig_configuration_profile.flags.name
  }
}
