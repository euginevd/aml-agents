terraform {
  required_version = ">= 1.17.3, < 1.18.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
  }
  # One state per environment: the pipeline passes bucket, key (<repo>/<env>.tfstate) and region at init.
  backend "s3" {}
}
