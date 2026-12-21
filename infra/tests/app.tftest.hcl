# Phase 8 app: agents on AgentCore Runtime, the Gateway target, guardrails, models, prompts, knowledge, the workflow
# and the stubs. Mocked providers only.

mock_provider "aws" {
  source = "./tests/mocks"
}

mock_provider "aws" {
  alias  = "melbourne"
  source = "./tests/mocks"
}

override_resource {
  target = aws_bedrock_inference_profile.own["haiku"]
  values = { arn = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/haiku" }
}

override_resource {
  target = aws_bedrock_inference_profile.own["sonnet"]
  values = { arn = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/sonnet" }
}

override_resource {
  target = aws_bedrock_inference_profile.own["opus"]
  values = { arn = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/opus" }
}

variables {
  environment              = "dev"
  commit                   = "0123456789abcdef0123456789abcdef01234567"
  image_tag                = "0123456789abcdef0123456789abcdef01234567"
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

run "six_runtimes_on_their_own_roles_in_the_vended_subnets" {
  command = apply

  assert {
    condition     = length(aws_bedrockagentcore_agent_runtime.agent) == 6
    error_message = "One runtime per agent."
  }
  assert {
    condition     = alltrue([for k, r in aws_bedrockagentcore_agent_runtime.agent : r.role_arn == module.agent_role[k].arn])
    error_message = "Each runtime runs as its own agent role."
  }
  assert {
    condition = alltrue([for r in aws_bedrockagentcore_agent_runtime.agent :
      one(r.network_configuration).network_mode == "VPC" &&
    one(one(r.network_configuration).network_mode_config).subnets == toset(["subnet-0mock00000000000a", "subnet-0mock00000000000b"])])
    error_message = "Runtimes attach to SUBNET_IDS_JSON (decision 0041)."
  }
  assert {
    condition     = one(one(aws_bedrockagentcore_agent_runtime.agent["drafter"].agent_runtime_artifact).container_configuration).container_uri == "222222222222.dkr.ecr.ap-southeast-2.amazonaws.com/amla-dev/mock:0123456789abcdef0123456789abcdef01234567"
    error_message = "Each runtime runs its own image at the released commit."
  }
}

run "models_and_tools_per_agent" {
  command = apply

  assert {
    condition     = aws_bedrockagentcore_agent_runtime.agent["triage"].environment_variables["AML_MODEL_PROFILE_ARN_TRIAGE"] == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/haiku"
    error_message = "Triage runs on the Haiku profile."
  }
  assert {
    condition     = aws_bedrockagentcore_agent_runtime.agent["checker"].environment_variables["AML_MODEL_PROFILE_ARN_CHECKER"] == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/opus"
    error_message = "The Checker runs on the Opus profile."
  }
  assert {
    condition = alltrue([for a in ["diligence", "transactions", "screening", "drafter"] :
    aws_bedrockagentcore_agent_runtime.agent[a].environment_variables["AML_MODEL_PROFILE_ARN_${upper(a)}"] == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/sonnet"])
    error_message = "Sonnet agents use the app's own Sonnet profile."
  }
  assert {
    condition     = toset([for p in aws_bedrock_inference_profile.own : p.name]) == toset(["amla-dev-syd-haiku", "amla-dev-syd-opus", "amla-dev-syd-sonnet"])
    error_message = "The app builds one profile per model, under its amla-<env> prefix (decision 0092)."
  }
  assert {
    condition     = aws_bedrockagentcore_agent_runtime.agent["drafter"].environment_variables["AML_MODEL_PROFILE_ARN_DRAFTER_CLOSURE"] == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/haiku" && !contains(keys(aws_bedrockagentcore_agent_runtime.agent["triage"].environment_variables), "AML_MODEL_PROFILE_ARN_TRIAGE_CLOSURE")
    error_message = "Only the Drafter gets a closure model, on the Haiku profile (decision 0095)."
  }
  assert {
    condition     = contains(jsondecode(local.agent_model_policy["drafter"]).Statement[0].Resource, "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/haiku") && !contains(jsondecode(local.agent_model_policy["screening"]).Statement[0].Resource, "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/haiku")
    error_message = "The Drafter's role may call the Haiku profile for closures; the other Sonnet agents may not."
  }
  assert {
    condition     = alltrue([for a, env in local.runtime_env : !contains(keys(env), "AML_MODEL_PROFILE_ARN")])
    error_message = "No agent gets a shared or vended profile, only its own model's (decision 0092)."
  }
  assert {
    condition = alltrue([for a in ["diligence", "transactions", "screening"] :
    aws_bedrockagentcore_agent_runtime.agent[a].environment_variables["AML_GATEWAY_URL"] == "https://amla-dev-syd-tools-abc123def4.gateway.bedrock-agentcore.ap-southeast-2.amazonaws.com/mcp"])
    error_message = "Investigators call the vended Gateway."
  }
  assert {
    condition     = !contains(keys(aws_bedrockagentcore_agent_runtime.agent["drafter"].environment_variables), "AML_GATEWAY_URL")
    error_message = "Agents without tools get no Gateway."
  }
  assert {
    condition     = alltrue([for a, r in aws_bedrockagentcore_agent_runtime.agent : r.environment_variables["AML_MODEL"] == "bedrock"])
    error_message = "Deployed agents never run on the model double."
  }
}

run "guardrail_per_agent_from_the_yaml" {
  command = apply

  assert {
    condition     = length(aws_bedrock_guardrail.agent) == 6 && aws_bedrock_guardrail.agent["checker"].name == "amla-dev-checker"
    error_message = "Six guardrails, one per agent."
  }
  assert {
    condition     = length(aws_bedrock_guardrail.agent["drafter"].contextual_grounding_policy_config) == 1 && length(aws_bedrock_guardrail.agent["triage"].contextual_grounding_policy_config) == 0
    error_message = "Only the Drafter's guardrail checks grounding."
  }
  assert {
    condition     = alltrue([for g in aws_bedrock_guardrail.agent : contains([for w in one(g.word_policy_config).words_config : w.text], "tell the customer")])
    error_message = "Every guardrail blocks tipping-off phrases."
  }
  assert {
    condition     = alltrue([for g in aws_bedrock_guardrail.agent : contains([for f in one(g.content_policy_config).filters_config : f.type], "PROMPT_ATTACK")])
    error_message = "Every guardrail filters prompt attacks."
  }
}

run "tools_sit_behind_the_vended_gateway" {
  command = apply

  assert {
    condition     = aws_bedrockagentcore_gateway_target.tools.gateway_identifier == "amla-dev-syd-tools-abc123def4" && aws_bedrockagentcore_gateway_target.tools.name == "tools"
    error_message = "The target goes on the vended gateway, named so the harness's tools___<tool> calls resolve."
  }
  assert {
    condition     = aws_lambda_permission.gateway.principal == "arn:aws:iam::222222222222:role/amla-dev-agent-gateway"
    error_message = "Only the vended gateway role invokes the tools."
  }
  assert {
    condition     = length(aws_lambda_function.tools.vpc_config) == 1 && aws_lambda_function.tools.environment[0].variables["BANK_CORE_BANKING_URL"] == "https://mockapi.execute-api.ap-southeast-2.amazonaws.com/stubs/core-banking"
    error_message = "In dev the tools reach the stubs from inside the VPC."
  }
}

run "no_gateway_policies_until_the_engine_is_vended" {
  command = apply

  assert {
    condition     = length(aws_bedrockagentcore_policy.gateway) == 0
    error_message = "With no vended policy engine, Cedar is checked in the tools Lambda only (decision 0073)."
  }
}

run "gateway_policies_name_the_agent_roles_and_the_vended_gateway" {
  command = apply
  variables {
    policy_engine_id = "amla_dev_syd_tools_policy-abc123def4"
  }

  assert {
    condition     = toset(keys(aws_bedrockagentcore_policy.gateway)) == toset(["diligence_tools", "screening_tools", "transactions_tools"])
    error_message = "One policy per agent with tools; agents without tools get none, so they're denied."
  }
  assert {
    condition     = aws_bedrockagentcore_policy.gateway["diligence_tools"].name == "amla_dev_diligence_tools" && aws_bedrockagentcore_policy.gateway["diligence_tools"].policy_engine_id == "amla_dev_syd_tools_policy-abc123def4"
    error_message = "Policies go into the vended engine."
  }
  assert {
    condition = alltrue([for p in aws_bedrockagentcore_policy.gateway :
      strcontains(one(one(p.definition).cedar).statement, "AgentCore::Gateway::\"arn:aws:bedrock-agentcore:ap-southeast-2:222222222222:gateway/amla-dev-syd-tools-abc123def4\"") &&
      strcontains(one(one(p.definition).cedar).statement, "assumed-role/amla-dev-agent-") &&
    !strcontains(one(one(p.definition).cedar).statement, "{{")])
    error_message = "Every placeholder is filled with the vended gateway ARN and agent roles."
  }
}

run "online_evals_score_every_runtime" {
  command = apply

  assert {
    condition     = alltrue([for c in aws_bedrockagentcore_online_evaluation_config.agents : c.enable_on_create && one(one(c.rule).sampling_config).sampling_percentage == 100])
    error_message = "Dev scores every trace (decision 0074)."
  }
  assert {
    condition     = length(flatten([for c in aws_bedrockagentcore_online_evaluation_config.agents : one(one(c.data_source_config).cloudwatch_logs).service_names])) == 6
    error_message = "All six runtimes are sources, each in exactly one configuration."
  }
  assert {
    condition     = one(one(aws_bedrockagentcore_online_evaluation_config.agents["sonnet"].data_source_config).cloudwatch_logs).service_names == tolist(["amla_dev_checker.DEFAULT"])
    error_message = "Sonnet judges the Checker's traces, and only those (decision 0093)."
  }
  assert {
    condition     = length(one(one(aws_bedrockagentcore_online_evaluation_config.agents["opus"].data_source_config).cloudwatch_logs).service_names) == 5 && !contains(one(one(aws_bedrockagentcore_online_evaluation_config.agents["opus"].data_source_config).cloudwatch_logs).service_names, "amla_dev_checker.DEFAULT")
    error_message = "Opus judges the other five agents, never the Checker."
  }
  assert {
    condition     = alltrue([for c in aws_bedrockagentcore_online_evaluation_config.agents : length(c.evaluator) == 5]) && aws_bedrockagentcore_evaluator.custom["tipping_off_opus"].evaluator_name == "amla_dev_tipping_off_opus"
    error_message = "Four built-in judges and the tipping-off judge in each configuration."
  }
  assert {
    condition     = one(one(one(one(aws_bedrockagentcore_evaluator.custom["tipping_off_opus"].evaluator_config).llm_as_a_judge).model_config).bedrock_evaluator_model_config).model_id == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/opus"
    error_message = "The Opus judge runs on the app's own Opus profile."
  }
  assert {
    condition     = one(one(one(one(aws_bedrockagentcore_evaluator.custom["tipping_off_sonnet"].evaluator_config).llm_as_a_judge).model_config).bedrock_evaluator_model_config).model_id == "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/sonnet"
    error_message = "The Sonnet judge runs on the app's own Sonnet profile."
  }
}

run "workflow_wired_to_its_steps" {
  command = apply

  assert {
    condition     = length(aws_lambda_function.step) == 11 && alltrue([for f in aws_lambda_function.step : tolist(f.architectures) == tolist(["arm64"]) && length(f.vpc_config) == 1])
    error_message = "Eleven ARM64 step functions in the VPC."
  }
  assert {
    condition     = !strcontains(aws_sfn_state_machine.workflow.definition, "$${step_")
    error_message = "Every step placeholder is filled."
  }
  assert {
    condition     = jsondecode(aws_cloudwatch_event_rule.assigned.event_pattern)["detail-type"] == ["alert.assigned"]
    error_message = "Runs start from alert.assigned (spec Technology 11)."
  }
  assert {
    condition     = length(jsondecode(aws_cloudwatch_event_rule.assigned.event_pattern).detail.alert_type) == 4
    error_message = "The intake rule takes the four alert types."
  }
  assert {
    condition     = one(aws_sfn_state_machine.workflow.logging_configuration).include_execution_data == false
    error_message = "Execution data stays out of the logs; the run documents are the record."
  }
  assert {
    condition     = aws_lambda_function.step["investigate"].environment[0].variables["AML_STEP"] == "investigate" && aws_lambda_function.step["investigate"].environment[0].variables["AML_RUN_BUCKET"] == "amla-dev-audit-syd-222222222222"
    error_message = "Steps know which step they are, and keep their documents in the audit bucket."
  }
}

run "stubs_in_dev_are_private" {
  command = apply

  assert {
    condition     = length(aws_lambda_function.stub) == 4 && one(aws_api_gateway_rest_api.stubs[0].endpoint_configuration).types == tolist(["PRIVATE"])
    error_message = "Four stub systems behind a private API."
  }
  assert {
    condition     = aws_lambda_function.stub["case-system"].reserved_concurrent_executions == 1
    error_message = "The case system stub runs one at a time (its state is in memory)."
  }
  assert {
    condition     = strcontains(aws_api_gateway_rest_api_policy.stubs[0].policy, "vpc-0mock000000000001")
    error_message = "Only the app's VPC can reach the stubs."
  }
}

run "knowledge_and_prompts_are_published" {
  command = apply

  assert {
    condition     = length(aws_s3_object.knowledge) == 7 && !contains(keys(aws_s3_object.knowledge), "README.md")
    error_message = "Every knowledge file but the README is published."
  }
  assert {
    condition     = one(aws_bedrockagent_knowledge_base.policy.storage_configuration).type == "S3_VECTORS"
    error_message = "Vectors in S3 Vectors."
  }
  assert {
    condition     = length(aws_bedrockagent_prompt.agent) == 6 && aws_bedrockagent_prompt.agent["checker"].default_variant == "v1"
    error_message = "Each prompt is published under agent.yaml's version."
  }
}

run "prod_reaches_the_bank_not_the_stubs" {
  command = apply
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
  assert {
    condition     = length(aws_lambda_function.stub) == 0 && length(aws_api_gateway_rest_api.stubs) == 0
    error_message = "No stubs in prod."
  }
  assert {
    condition     = alltrue([for c in aws_bedrockagentcore_online_evaluation_config.agents : !c.enable_on_create && one(one(c.rule).sampling_config).sampling_percentage == 10])
    error_message = "Prod samples 10% and starts off until the model owner signs off the judges."
  }
  assert {
    condition     = aws_lambda_function.tools.environment[0].variables["BANK_CORE_BANKING_URL"] == "https://core-banking.bank.internal/api"
    error_message = "Prod tools reach the bank's own systems."
  }
}

run "agents_call_models_only_through_their_own_guardrail" {
  command = apply

  assert {
    condition = alltrue([for a in ["triage", "diligence", "transactions", "screening", "drafter", "checker"] :
      jsondecode(local.agent_model_policy[a]).Statement[0].Condition.StringEquals["bedrock:GuardrailIdentifier"] == "${aws_bedrock_guardrail.agent[a].guardrail_arn}:${aws_bedrock_guardrail_version.agent[a].version}" &&
      jsondecode(local.agent_model_policy[a]).Statement[1].Effect == "Deny" &&
      jsondecode(local.agent_model_policy[a]).Statement[1].Condition.StringNotEquals["bedrock:GuardrailIdentifier"] == "${aws_bedrock_guardrail.agent[a].guardrail_arn}:${aws_bedrock_guardrail_version.agent[a].version}"
    ])
    error_message = "A model call without the agent's pinned guardrail version is denied (decision 0081)."
  }
  assert {
    condition     = !contains(jsondecode(local.agent_model_policy["triage"]).Statement[0].Resource, "arn:aws:bedrock:*:222222222222:application-inference-profile/*")
    error_message = "An agent may use only its own inference profile, not every profile in the account."
  }
  assert {
    condition     = alltrue([for a, p in local.agent_model_policy : !strcontains(p, "bedrock-agentcore:RetrieveMemoryRecords") && !contains(keys(local.runtime_env[a]), "AML_MEMORY_ID")])
    error_message = "The agents don't use AgentCore Memory, so they get no access to it: nothing can carry across cases (decision 0081)."
  }
}

run "prod_needs_the_gateway_policy_engine" {
  command = plan
  variables {
    environment              = "prod"
    gateway_id               = "amla-prod-syd-tools-abc123def4"
    permissions_boundary_arn = "arn:aws:iam::222222222222:policy/amla-prod-boundary"
    memory_id                = "amla_prod_syd_memory-AbC123dEf4"
    policy_engine_id         = ""
    tags = {
      app-code            = "amla", owner = "amla-owners", cost-centre = "cc-4521", environment = "prod"
      data-classification = "restricted", criticality = "important", repo = "amla"
    }
  }
  expect_failures = [terraform_data.vended_ids]
}
