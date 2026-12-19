# No network is built here (decision 0041): the VPC, subnets and endpoints are vended. The app adds one security
# group for its own functions and runtimes, with HTTPS out only (to the endpoints, the bank's systems over the
# hub, and the private stub API) and nothing in.

locals {
  in_vpc = var.vpc_id != ""
}

resource "aws_security_group" "app" {
  count       = local.in_vpc ? 1 : 0
  name        = "${local.name}-app"
  description = "AgentCore Runtime and the app's Lambda functions: HTTPS out only"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_egress_rule" "https" {
  count             = local.in_vpc ? 1 : 0
  security_group_id = aws_security_group.app[0].id
  description       = "HTTPS to AWS endpoints and, through the hub's inspection, the bank's systems"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = "0.0.0.0/0"
}
