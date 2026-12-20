# Phase 8 foundation: vended lookups, tags, guards, storage and its Melbourne copies, images, grants and flags.
# Mocked providers only: nothing here talks to AWS.

mock_provider "aws" {
  source = "./tests/mocks"
}

mock_provider "aws" {
  alias  = "melbourne"
  source = "./tests/mocks"
}

override_data {
  target = module.vended.data.aws_bedrock_inference_profiles.app[0]
  values = {
    inference_profile_summaries = [
      {
        inference_profile_name = "amla-dev-syd"
        inference_profile_arn  = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mockdev"
        inference_profile_id   = "mockdev"
        created_at             = "", description = "", status = "ACTIVE", type = "APPLICATION", updated_at = "", models = []
      },
      {
        inference_profile_name = "something-else"
        inference_profile_arn  = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/other"
        inference_profile_id   = "other"
        created_at             = "", description = "", status = "ACTIVE", type = "APPLICATION", updated_at = "", models = []
      },
    ]
  }
}

variables {
  environment              = "dev"
  commit                   = "0123456789abcdef0123456789abcdef01234567"
  vpc_id                   = "vpc-0mock000000000001"
  subnet_ids               = ["subnet-0mock00000000000a", "subnet-0mock00000000000b"]
  gateway_id               = "amla-dev-syd-tools-abc123def4"
  permissions_boundary_arn = "arn:aws:iam::222222222222:policy/amla-dev-boundary"
  memory_id                = "amla_dev_syd_memory-AbC123dEf4"
  tags = {
    app-code            = "amla", owner = "amla-owners", cost-centre = "cc-4521", environment = "dev"
    data-classification = "restricted", criticality = "important", repo = "amla", backup = "tier-important"
  }
}

run "dev_finds_vended_pieces_by_name" {
  command = plan

  assert {
    condition     = module.vended.names.gateway == "amla-dev-syd-tools" && module.vended.names.profile == "amla-dev-syd"
    error_message = "Vended names must follow the landing zone (decision 0040)."
  }
  assert {
    condition     = module.vended.names.memory == "amla_dev_syd_memory" && module.vended.names.kms_alias == "alias/amla-dev"
    error_message = "Memory and KMS names must follow the landing zone."
  }
  assert {
    condition     = module.vended.permissions_boundary_arn == "arn:aws:iam::222222222222:policy/amla-dev-boundary"
    error_message = "App roles take the vended boundary from PERMISSIONS_BOUNDARY_ARN."
  }
  assert {
    condition     = module.vended.inference_profile_arn == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mockdev"
    error_message = "The profile must be the one named amla-dev-syd."
  }
  assert {
    condition     = module.vended.gateway_url == "https://amla-dev-syd-tools-abc123def4.gateway.bedrock-agentcore.ap-southeast-2.amazonaws.com/mcp"
    error_message = "The investigators need the vended gateway's MCP URL."
  }
}

# Decision 0080: the app makes each agent's role and workload identity, inside the vended boundary.
run "each_agent_gets_its_own_role_and_identity" {
  command = plan

  assert {
    condition     = length(module.agent_role) == 6 && module.agent_role["checker"].name == "amla-dev-agent-checker"
    error_message = "Six agents, six roles named amla-<env>-agent-<name>."
  }
  assert {
    condition     = length(aws_bedrockagentcore_workload_identity.agent) == 6 && aws_bedrockagentcore_workload_identity.agent["triage"].name == "amla-dev-triage"
    error_message = "Six agents, six workload identities named amla-<env>-<name>."
  }
  assert {
    condition     = aws_bedrockagentcore_agent_runtime.agent["triage"].environment_variables["AML_WORKLOAD_IDENTITY"] == "amla-dev-triage"
    error_message = "Each runtime gets its own workload identity's name."
  }
  assert {
    condition     = alltrue([for k, r in module.role : startswith(r.name, "amla-dev-")]) && length(module.role) >= 9
    error_message = "Every app role is named amla-<env>-<name>."
  }
}


run "dev_builds_nothing_the_landing_zone_vends" {
  command = plan

  assert {
    condition     = alltrue([for k, v in module.vended.stand_ins : length(v) == 0]) && module.vended.lookups == 2
    error_message = "With standalone off, nothing vended is recreated."
  }
}

run "every_resource_gets_six_tags" {
  command = plan

  assert {
    condition     = length(setsubtract(["app-code", "environment", "owner", "cost-centre", "data-classification", "criticality"], keys(local.tags))) == 0
    error_message = "All six mandatory tags must reach default_tags."
  }
  assert {
    condition     = local.tags["commit"] == "0123456789abcdef0123456789abcdef01234567"
    error_message = "The pipeline stamps the commit."
  }
}

run "missing_tag_is_caught" {
  command = plan
  variables {
    tags = { app-code = "amla", environment = "dev" }
  }
  expect_failures = [check.mandatory_tags]
}

run "audit_record_is_locked_and_copied_to_melbourne" {
  command = plan

  assert {
    condition     = aws_s3_bucket.this["audit"].object_lock_enabled && aws_s3_bucket.replica["audit"].object_lock_enabled
    error_message = "The audit record is immutable in both regions."
  }
  assert {
    condition     = one(one(aws_s3_bucket_object_lock_configuration.audit.rule).default_retention).days == 2555
    error_message = "Seven years of retention (decision 0027)."
  }
  assert {
    condition     = aws_s3_bucket.replica["audit"].bucket == "amla-dev-audit-mel-222222222222"
    error_message = "Melbourne copies are named for Melbourne (decision 0042)."
  }
  assert {
    condition     = alltrue([for r in aws_s3_bucket_replication_configuration.this : one(one(one(r.rule).destination).replication_time).status == "Enabled"])
    error_message = "Both buckets replicate with time control."
  }
  assert {
    condition     = alltrue([for p in aws_s3_bucket_public_access_block.this : p.block_public_acls && p.restrict_public_buckets])
    error_message = "No public buckets (GR-03)."
  }
  assert {
    condition     = alltrue([for e in aws_s3_bucket_server_side_encryption_configuration.this : one(one(e.rule).apply_server_side_encryption_by_default).kms_master_key_id == "arn:aws:kms:ap-southeast-2:222222222222:key/00000000-0000-4000-8000-000000000001"])
    error_message = "Sydney buckets use the vended key (GR-04)."
  }
}

run "images_are_immutable_and_copied" {
  command = plan

  assert {
    condition     = length(aws_ecr_repository.this) == 9 && contains(keys(aws_ecr_repository.this), "stubs")
    error_message = "Six agents, workflow, tools and stubs in dev."
  }
  assert {
    condition     = alltrue([for r in aws_ecr_repository.this : r.image_tag_mutability == "IMMUTABLE" && one(r.image_scanning_configuration).scan_on_push])
    error_message = "Images are immutable and scanned."
  }
  assert {
    condition     = one(one(one(aws_ecr_replication_configuration.melbourne.replication_configuration).rule).destination).region == "ap-southeast-4"
    error_message = "Images are copied to Melbourne."
  }
  assert {
    condition     = length(aws_s3_object.prompt) == 6
    error_message = "Each agent's prompt is published with the release."
  }
}

run "grants_expire_and_flags_are_validated" {
  command = plan

  assert {
    condition     = one(aws_dynamodb_table.grants.ttl).enabled && one(aws_dynamodb_table.grants.ttl).attribute_name == "ttl"
    error_message = "Run grants expire by TTL (decision 0049)."
  }
  assert {
    condition     = one(aws_appconfig_configuration_profile.flags.validator).type == "JSON_SCHEMA"
    error_message = "AppConfig must validate flags against flags/validator.schema.json."
  }
  assert {
    condition     = jsondecode(aws_appconfig_hosted_configuration_version.flags.content).values.agents_enabled.enabled
    error_message = "The dev flags ship with the agents on."
  }
  assert {
    condition     = aws_appconfig_deployment_strategy.now.deployment_duration_in_minutes == 0
    error_message = "Flag changes, the kill switch included, apply at once."
  }
}

run "prod_has_no_stubs_and_a_compliance_lock" {
  command = plan
  variables {
    environment              = "prod"
    gateway_id               = "amla-prod-syd-tools-abc123def4"
    permissions_boundary_arn = "arn:aws:iam::222222222222:policy/amla-prod-boundary"
    memory_id                = "amla_prod_syd_memory-AbC123dEf4"
    policy_engine_id         = "amla_prod_syd_tools_policy-abc123def4"
    tags = {
      app-code            = "amla", owner = "amla-owners", cost-centre = "cc-4521", environment = "prod"
      data-classification = "restricted", criticality = "important", repo = "amla"
    }
  }
  override_data {
    target = module.vended.data.aws_bedrock_inference_profiles.app[0]
    values = {
      inference_profile_summaries = [{
        inference_profile_name = "amla-prod-syd"
        inference_profile_arn  = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mockprod"
        inference_profile_id   = "mockprod"
        created_at             = "", description = "", status = "ACTIVE", type = "APPLICATION", updated_at = "", models = []
      }]
    }
  }

  assert {
    condition     = !contains(keys(aws_ecr_repository.this), "stubs")
    error_message = "No stub images in prod."
  }
  assert {
    condition     = one(one(aws_s3_bucket_object_lock_configuration.audit.rule).default_retention).mode == "COMPLIANCE"
    error_message = "Prod's audit lock is compliance mode: nobody can shorten it."
  }
  assert {
    condition     = aws_dynamodb_table.grants.deletion_protection_enabled
    error_message = "Prod tables are protected from deletion."
  }
}

run "stubs_blocked_in_prod" {
  command = plan
  variables {
    environment              = "prod"
    deploy_flags             = { stubs = true }
    gateway_id               = "amla-prod-syd-tools-abc123def4"
    permissions_boundary_arn = "arn:aws:iam::222222222222:policy/amla-prod-boundary"
    memory_id                = "amla_prod_syd_memory-AbC123dEf4"
    policy_engine_id         = "amla_prod_syd_tools_policy-abc123def4"
    tags = {
      app-code            = "amla", owner = "amla-owners", cost-centre = "cc-4521", environment = "prod"
      data-classification = "restricted", criticality = "important", repo = "amla"
    }
  }
  override_data {
    target = module.vended.data.aws_bedrock_inference_profiles.app[0]
    values = {
      inference_profile_summaries = [{
        inference_profile_name = "amla-prod-syd"
        inference_profile_arn  = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mockprod"
        inference_profile_id   = "mockprod"
        created_at             = "", description = "", status = "ACTIVE", type = "APPLICATION", updated_at = "", models = []
      }]
    }
  }
  expect_failures = [terraform_data.guards]
}

run "sandbox_blocked_in_a_landing_zone_account" {
  command = plan
  variables {
    deploy_flags = { sandbox = true }
  }
  expect_failures = [terraform_data.guards]
}

run "standalone_blocked_in_a_landing_zone_account" {
  command = plan
  variables {
    deploy_flags = { standalone = true }
  }
  expect_failures = [terraform_data.guards]
}

run "vended_network_required" {
  command = plan
  variables {
    subnet_ids = ["subnet-0mock00000000000a"]
  }
  expect_failures = [terraform_data.guards]
}

run "tags_must_match_environment" {
  command = plan
  variables {
    environment              = "test"
    gateway_id               = "amla-test-syd-tools-abc123def4"
    permissions_boundary_arn = "arn:aws:iam::222222222222:policy/amla-test-boundary"
    memory_id                = "amla_test_syd_memory-AbC123dEf4"
  }
  override_data {
    target = module.vended.data.aws_bedrock_inference_profiles.app[0]
    values = {
      inference_profile_summaries = [{
        inference_profile_name = "amla-test-syd"
        inference_profile_arn  = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mocktest"
        inference_profile_id   = "mocktest"
        created_at             = "", description = "", status = "ACTIVE", type = "APPLICATION", updated_at = "", models = []
      }]
    }
  }
  expect_failures = [terraform_data.guards]
}

run "gateway_id_must_be_looked_up" {
  command = plan
  variables {
    gateway_id = ""
  }
  expect_failures = [terraform_data.vended_ids]
}

run "profile_must_exist" {
  command = plan
  override_data {
    target = module.vended.data.aws_bedrock_inference_profiles.app[0]
    values = { inference_profile_summaries = [] }
  }
  expect_failures = [terraform_data.vended_ids]
}

run "sandbox_builds_stand_ins_with_the_same_names" {
  command = plan
  variables {
    environment = "sbx"
    vpc_id      = ""
    subnet_ids  = []
    gateway_id  = ""
    memory_id   = ""
    tags = {
      app-code            = "amla", owner = "amla-owners", cost-centre = "cc-4521", environment = "sbx"
      data-classification = "internal", criticality = "standard", repo = "amla"
    }
  }

  assert {
    condition     = module.vended.stand_ins.gateway == ["amla-sbx-syd-tools"] && module.vended.stand_ins.memory == ["amla_sbx_syd_memory"]
    error_message = "The stand-in gateway takes the vended name."
  }
  assert {
    condition     = module.vended.stand_ins.profile == ["amla-sbx-syd"] && module.vended.stand_ins.boundary == ["amla-sbx-boundary"] && module.agent_role["drafter"].name == "amla-sbx-agent-drafter"
    error_message = "Stand-ins for the profile and the boundary; the app's own agent roles as usual."
  }
  assert {
    condition     = module.vended.lookups == 0
    error_message = "No lookups in standalone mode."
  }
  assert {
    condition     = module.vended.stand_ins.engine == ["amla_sbx_syd_tools_policy"] && length(aws_bedrockagentcore_policy.gateway) == 3
    error_message = "The stand-in gateway gets its own policy engine and the three agents' policies (decision 0073)."
  }
}
