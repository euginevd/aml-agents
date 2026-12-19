# Prompts are written and reviewed in Git (decision 0009) and published to Bedrock Prompt Management on every
# release. The provider can't cut prompt versions, so the deploy job does it after apply (create-prompt-version).
# The runtime image carries the same prompt, pinned by hash in agent.yaml; the published version is the record of
# what ran, and both carry agent.yaml's prompt version.

resource "aws_bedrockagent_prompt" "agent" {
  for_each                    = toset(local.agents)
  name                        = "${local.name}-${each.key}"
  description                 = "app/agents/${each.key}/prompt.md, version ${local.agent_config[each.key].prompt.version}"
  customer_encryption_key_arn = local.kms_key_arn
  default_variant             = "v${local.agent_config[each.key].prompt.version}"

  variant {
    name          = "v${local.agent_config[each.key].prompt.version}"
    model_id      = local.profile_for[each.key]
    template_type = "TEXT"

    inference_configuration {
      text {
        temperature = local.agent_config[each.key].model.temperature
        max_tokens  = local.agent_config[each.key].model.max_tokens
      }
    }

    template_configuration {
      text {
        text = file("${path.module}/../app/agents/${each.key}/prompt.md")
      }
    }

    metadata {
      key   = "sha256"
      value = local.agent_config[each.key].prompt.sha256
    }
  }
}
