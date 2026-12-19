# Model access (decision 0052). The Sonnet agents use the vended profile aml-agents-<env>-syd. Triage (Haiku) and
# the Checker (Opus) get application profiles of their own, built the way the landing zone builds its one: copied
# from the au. system profile, so inference stays in Australia and spend carries the tags. The eval judge uses
# the Opus profile, so it's never the model of the agent it scores.

locals {
  agent_config = { for a in local.agents : a => yamldecode(file("${path.module}/../app/agents/${a}/agent.yaml")) }
  own_profiles = {
    haiku = "au.anthropic.claude-haiku-5-5-v1:0"
    opus  = "au.anthropic.claude-opus-5-5-v1:0"
  }
  profile_for = {
    for a, c in local.agent_config : a => (
      c.model.family == "sonnet" ? module.vended.inference_profile_arn : aws_bedrock_inference_profile.own[c.model.family].arn
    )
  }
}

resource "aws_bedrock_inference_profile" "own" {
  for_each    = local.own_profiles
  name        = "${local.name}-${local.syd}-${each.key}"
  description = "${each.key} for ${join(" and ", [for a, c in local.agent_config : a if c.model.family == each.key])}; tags carry spend to the cost centre"
  model_source {
    copy_from = "arn:aws:bedrock:${var.region}:${local.account_id}:inference-profile/${each.value}"
  }
}

check "agent_models_match_profiles" {
  assert {
    condition = alltrue([
      for a, c in local.agent_config : c.model.family == "sonnet" || local.own_profiles[c.model.family] == c.model.id
    ])
    error_message = "An agent.yaml names a model with no profile here."
  }
}
