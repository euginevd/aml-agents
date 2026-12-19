# Mock data for the AWS provider. Fictional IDs only.
mock_data "aws_caller_identity" {
  defaults = {
    account_id = "222222222222"
    arn        = "arn:aws:sts::222222222222:assumed-role/aml-agents-deploy/pipeline"
    user_id    = "AROAEXAMPLE:pipeline"
  }
}

mock_data "aws_iam_role" {
  defaults = {
    arn = "arn:aws:iam::222222222222:role/aml-agents-dev-agent-mock"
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
