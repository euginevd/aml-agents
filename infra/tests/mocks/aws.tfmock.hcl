# Mock data for the AWS provider. Fictional IDs only.
mock_data "aws_caller_identity" {
  defaults = {
    account_id = "222222222222"
    arn        = "arn:aws:sts::222222222222:assumed-role/amla-deploy/pipeline"
    user_id    = "AROAEXAMPLE:pipeline"
  }
}

mock_data "aws_iam_role" {
  defaults = {
    arn = "arn:aws:iam::222222222222:role/amla-dev-agent-mock"
  }
}

mock_data "aws_kms_alias" {
  defaults = {
    target_key_arn = "arn:aws:kms:ap-southeast-2:222222222222:key/00000000-0000-4000-8000-000000000001"
  }
}

mock_data "aws_iam_policy_document" {
  defaults = {
    json = "{\"Version\":\"2012-10-17\",\"Statement\":[]}"
  }
}

mock_resource "aws_kms_key" {
  defaults = {
    arn = "arn:aws:kms:ap-southeast-4:222222222222:key/00000000-0000-4000-8000-000000000002"
  }
}

mock_resource "aws_iam_role" {
  defaults = {
    arn = "arn:aws:iam::222222222222:role/mock"
  }
}

mock_resource "aws_s3_bucket" {
  defaults = {
    arn = "arn:aws:s3:::mock-bucket"
  }
}

mock_resource "aws_lambda_function" {
  defaults = {
    arn        = "arn:aws:lambda:ap-southeast-2:222222222222:function:mock"
    invoke_arn = "arn:aws:apigateway:ap-southeast-2:lambda:path/2015-03-31/functions/arn:aws:lambda:ap-southeast-2:222222222222:function:mock/invocations"
  }
}

mock_resource "aws_api_gateway_rest_api" {
  defaults = {
    execution_arn = "arn:aws:execute-api:ap-southeast-2:222222222222:mockapi"
  }
}

mock_resource "aws_api_gateway_stage" {
  defaults = {
    invoke_url = "https://mockapi.execute-api.ap-southeast-2.amazonaws.com/stubs"
  }
}

mock_resource "aws_bedrockagentcore_agent_runtime" {
  defaults = {
    agent_runtime_arn = "arn:aws:bedrock-agentcore:ap-southeast-2:222222222222:runtime/mock"
  }
}

mock_resource "aws_bedrock_inference_profile" {
  defaults = {
    arn = "arn:aws:bedrock:ap-southeast-2:222222222222:application-inference-profile/mockown"
  }
}

mock_resource "aws_cloudwatch_log_group" {
  defaults = {
    arn = "arn:aws:logs:ap-southeast-2:222222222222:log-group:mock"
  }
}

mock_resource "aws_bedrock_guardrail" {
  defaults = {
    guardrail_arn = "arn:aws:bedrock:ap-southeast-2:222222222222:guardrail/mockguard01"
    guardrail_id  = "mockguard01"
  }
}

mock_resource "aws_appconfig_application" {
  defaults = {
    id = "abc1234"
  }
}

mock_resource "aws_appconfig_environment" {
  defaults = {
    environment_id = "env1234"
  }
}

mock_resource "aws_appconfig_configuration_profile" {
  defaults = {
    configuration_profile_id = "prf1234"
  }
}

mock_resource "aws_appconfig_deployment_strategy" {
  defaults = {
    id = "str1234"
  }
}

mock_resource "aws_s3vectors_index" {
  defaults = {
    index_arn = "arn:aws:s3vectors:ap-southeast-2:222222222222:bucket/amla-dev-knowledge/index/policy"
  }
}

mock_resource "aws_bedrockagent_knowledge_base" {
  defaults = {
    arn = "arn:aws:bedrock:ap-southeast-2:222222222222:knowledge-base/MOCKKB0001"
    id  = "MOCKKB0001"
  }
}

mock_resource "aws_bedrockagent_prompt" {
  defaults = {
    arn = "arn:aws:bedrock:ap-southeast-2:222222222222:prompt/MOCKPROMPT"
  }
}

mock_resource "aws_cloudwatch_event_bus" {
  defaults = {
    arn = "arn:aws:events:ap-southeast-2:222222222222:event-bus/mock"
  }
}

mock_resource "aws_sfn_state_machine" {
  defaults = {
    arn = "arn:aws:states:ap-southeast-2:222222222222:stateMachine:mock"
  }
}

mock_resource "aws_dynamodb_table" {
  defaults = {
    arn = "arn:aws:dynamodb:ap-southeast-2:222222222222:table/mock"
  }
}

mock_resource "aws_ecr_repository" {
  defaults = {
    arn            = "arn:aws:ecr:ap-southeast-2:222222222222:repository/mock"
    repository_url = "222222222222.dkr.ecr.ap-southeast-2.amazonaws.com/amla-dev/mock"
  }
}

mock_resource "aws_security_group" {
  defaults = {
    id = "sg-0mock000000000001"
  }
}

mock_resource "aws_sns_topic" {
  defaults = {
    arn = "arn:aws:sns:ap-southeast-2:222222222222:mock"
  }
}

mock_resource "aws_kinesis_firehose_delivery_stream" {
  defaults = {
    arn = "arn:aws:firehose:ap-southeast-2:222222222222:deliverystream/mock"
  }
}

mock_resource "aws_cloudwatch_event_rule" {
  defaults = {
    arn = "arn:aws:events:ap-southeast-2:222222222222:rule/mock"
  }
}

mock_resource "aws_bedrockagentcore_evaluator" {
  defaults = {
    evaluator_id  = "amla_dev_tipping_off-abc123def4"
    evaluator_arn = "arn:aws:bedrock-agentcore:ap-southeast-2:222222222222:evaluator/amla_dev_tipping_off-abc123def4"
  }
}

mock_resource "aws_bedrockagentcore_policy_engine" {
  defaults = {
    policy_engine_id  = "amla_sbx_syd_tools_policy-abc123def4"
    policy_engine_arn = "arn:aws:bedrock-agentcore:ap-southeast-2:222222222222:policy-engine/amla_sbx_syd_tools_policy-abc123def4"
  }
}
