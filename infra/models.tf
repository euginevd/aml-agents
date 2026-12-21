# Model access (decision 0092, replacing 0052). The app builds one application inference profile per model it uses,
# amla-<env>-syd-haiku, -sonnet and -opus, copied from the au. system profile so inference stays in Australia and spend
# carries the cost tags. The landing zone approves the models and lets tenants create profiles under their name
# prefix; it vends none that this app uses. Each agent calls the profile for the model its agent.yaml pins.

locals {
  agent_config = { for a in local.agents : a => yamldecode(file("${path.module}/../app/agents/${a}/agent.yaml")) }
  own_profiles = {
    haiku  = "au.anthropic.claude-haiku-5-5"
    sonnet = "au.anthropic.claude-sonnet-5-5"
    opus   = "au.anthropic.claude-opus-5-5"
  }
  profile_for = { for a, c in local.agent_config : a => aws_bedrock_inference_profile.own[c.model.family].arn }
  # The Drafter's closure model (decision 0095): Haiku writes closures for likely false positives when the flag is on.
  closure_profile_for = {
    for a, c in local.agent_config : a => aws_bedrock_inference_profile.own[c.closure_model.family].arn
    if try(c.closure_model.family, null) != null
  }
  profiles_of = { for a in local.agents : a => compact([local.profile_for[a], lookup(local.closure_profile_for, a, "")]) }
}

resource "aws_bedrock_inference_profile" "own" {
  for_each    = local.own_profiles
  name        = "${local.name}-${local.syd}-${each.key}"
  description = "${each.key} for ${join(", ", concat([for a, c in local.agent_config : a if c.model.family == each.key], [for a, c in local.agent_config : "${a} closures" if try(c.closure_model.family, "") == each.key]))}; tags carry spend to the cost centre"
  model_source {
    copy_from = "arn:aws:bedrock:${var.region}:${local.account_id}:inference-profile/${each.value}"
  }
}

check "agent_models_match_profiles" {
  assert {
    condition = alltrue(concat(
      [for a, c in local.agent_config : lookup(local.own_profiles, c.model.family, "") == c.model.id],
      [for a, c in local.agent_config : lookup(local.own_profiles, c.closure_model.family, "") == c.closure_model.id if try(c.closure_model, null) != null],
    ))
    error_message = "An agent.yaml names a model with no profile here."
  }
}
