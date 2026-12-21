# Runtime flags in AppConfig (spec Technology 6, decisions 0035 and 0036). flags/<env>.json is the hosted
# configuration and flags/validator.schema.json rejects anything outside the allowed ranges. Flag changes deploy
# all at once, so the kill switch takes effect on the next step of every run.

locals {
  flags_env      = var.environment == "sbx" ? "dev" : var.environment
  flags_document = file("${path.module}/../flags/${local.flags_env}.json")
}

resource "aws_appconfig_application" "this" {
  name        = local.name
  description = "Runtime flags for the AML agents"
}

resource "aws_appconfig_environment" "this" {
  name           = var.environment
  application_id = aws_appconfig_application.this.id
}

resource "aws_appconfig_configuration_profile" "flags" {
  name               = "flags"
  application_id     = aws_appconfig_application.this.id
  location_uri       = "hosted"
  type               = "AWS.AppConfig.FeatureFlags"
  kms_key_identifier = local.kms_key_arn

  validator {
    type    = "JSON_SCHEMA"
    content = file("${path.module}/../flags/validator.schema.json")
  }
}

resource "aws_appconfig_hosted_configuration_version" "flags" {
  application_id           = aws_appconfig_application.this.id
  configuration_profile_id = aws_appconfig_configuration_profile.flags.configuration_profile_id
  content_type             = "application/json"
  content                  = local.flags_document
  description              = "flags/${local.flags_env}.json at ${var.commit}"
}

resource "aws_appconfig_deployment_strategy" "now" {
  name                           = "${local.name}-all-at-once"
  description                    = "Flags apply at once: a kill switch can't wait for a bake time"
  deployment_duration_in_minutes = 0
  final_bake_time_in_minutes     = 0
  growth_factor                  = 100
  growth_type                    = "LINEAR"
  replicate_to                   = "NONE"
}

resource "aws_appconfig_deployment" "flags" {
  application_id           = aws_appconfig_application.this.id
  environment_id           = aws_appconfig_environment.this.environment_id
  configuration_profile_id = aws_appconfig_configuration_profile.flags.configuration_profile_id
  configuration_version    = aws_appconfig_hosted_configuration_version.flags.version_number
  deployment_strategy_id   = aws_appconfig_deployment_strategy.now.id
  kms_key_identifier       = local.kms_key_arn
  description              = "Release ${var.commit}"
}
