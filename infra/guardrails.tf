# One Bedrock Guardrails profile per agent (decision 0050), built from policies/guardrails/<agent>.yaml. A new
# version is cut whenever the file changes, and the agent's runtime is pinned to that version.

locals {
  guardrails = { for a in local.agents : a => yamldecode(file("${path.module}/../policies/guardrails/${a}.yaml")) }
}

resource "aws_bedrock_guardrail" "agent" {
  for_each                  = local.guardrails
  name                      = "${local.name}-${each.key}"
  description               = each.value.description
  blocked_input_messaging   = each.value.blocked_input_messaging
  blocked_outputs_messaging = each.value.blocked_outputs_messaging
  kms_key_arn               = local.kms_key_arn

  content_policy_config {
    dynamic "filters_config" {
      for_each = each.value.content_policy.filters
      content {
        type            = filters_config.value.type
        input_strength  = filters_config.value.input_strength
        output_strength = filters_config.value.output_strength
      }
    }
  }

  sensitive_information_policy_config {
    dynamic "pii_entities_config" {
      for_each = each.value.sensitive_information.pii_entities
      content {
        type   = pii_entities_config.value.type
        action = pii_entities_config.value.action
      }
    }
    dynamic "regexes_config" {
      for_each = each.value.sensitive_information.regexes
      content {
        name        = regexes_config.value.name
        pattern     = regexes_config.value.pattern
        action      = regexes_config.value.action
        description = regexes_config.value.description
      }
    }
  }

  dynamic "topic_policy_config" {
    for_each = try(each.value.topic_policy.topics, []) == [] ? [] : [each.value.topic_policy]
    content {
      dynamic "topics_config" {
        for_each = topic_policy_config.value.topics
        content {
          name       = topics_config.value.name
          type       = topics_config.value.type
          definition = topics_config.value.definition
          examples   = topics_config.value.examples
        }
      }
    }
  }

  dynamic "word_policy_config" {
    for_each = try(each.value.word_policy, null) == null ? [] : [each.value.word_policy]
    content {
      dynamic "words_config" {
        for_each = word_policy_config.value.words
        content {
          text           = words_config.value
          input_enabled  = word_policy_config.value.input_enabled
          output_enabled = word_policy_config.value.output_enabled
        }
      }
      dynamic "managed_word_lists_config" {
        for_each = word_policy_config.value.managed_word_lists
        content {
          type = managed_word_lists_config.value
        }
      }
    }
  }

  dynamic "contextual_grounding_policy_config" {
    for_each = try(each.value.contextual_grounding, null) == null ? [] : [each.value.contextual_grounding]
    content {
      filters_config {
        type      = "GROUNDING"
        threshold = contextual_grounding_policy_config.value.grounding_threshold
      }
      filters_config {
        type      = "RELEVANCE"
        threshold = contextual_grounding_policy_config.value.relevance_threshold
      }
    }
  }
}

resource "aws_bedrock_guardrail_version" "agent" {
  for_each      = aws_bedrock_guardrail.agent
  guardrail_arn = each.value.guardrail_arn
  description   = "policies/guardrails/${each.key}.yaml at ${var.commit}"
  lifecycle {
    replace_triggered_by = [aws_bedrock_guardrail.agent[each.key]]
  }
}
