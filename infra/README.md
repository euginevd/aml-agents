# infra

Terraform for one environment at a time, on top of what the landing zone vends. One root, one state per environment
(`<repo>/<env>.tfstate` in the vended state bucket). Only the pipeline applies it.

| File | Builds |
| --- | --- |
| `vended.tf`, `modules/vended/` | Takes the landing zone's permissions boundary and finds its KMS key, inference profile, gateway and memory by name; builds same-named stand-ins only in the sandbox |
| `roles.tf` | Every IAM role the app's services use, through the landing zone's app-role module (decision 0080) |
| `storage.tf` | The audit bucket (seven-year object lock) and the artefacts bucket, each copied to Melbourne |
| `registry.tf` | ECR repositories for every image, copied to Melbourne |
| `grants.tf` | The run grant table |
| `flags.tf` | AppConfig flags from `flags/<env>.json`, validated by `flags/validator.schema.json` |
| `models.tf` | The Haiku and Opus application profiles for Triage and the Checker |
| `guardrails.tf` | A guardrail per agent from `policies/guardrails/<agent>.yaml` |
| `prompts.tf` | Each prompt published to Bedrock Prompt Management |
| `knowledge.tf` | The policy knowledge base over `knowledge/`, on S3 Vectors |
| `tools.tf` | The tools Lambda and its target on the vended gateway, from `gateway-tools.json` |
| `agents.tf` | Six AgentCore runtimes in the vended subnets, each with its own role and workload identity |
| `workflow.tf` | The step Lambdas, the state machine and the alert.assigned intake rule |
| `stubs.tf` | The stub bank behind a private API (dev and test only) |
| `observability.tf` | Alarms for every signal in spec Operations 2, the dashboard and the SMR deadline watch |
| `audit_log.tf` | Copies tool-call audit lines to the audit bucket |
| `network.tf`, `logs.tf` | The app's security group and log groups (no network is built) |
| `settings/<env>.yaml` | Deploy flags and the settings that differ by environment. No secrets |
| `scripts/` | `plan.sh` and `deploy.sh`, which the pipeline runs (decision 0067), `env.sh`, which they share, and `check_roles.py`, which `just check` runs |
| `.checkov.yaml` | Checkov settings for the landing zone's policy checks, with a reason beside every skip (decision 0069) |

Inputs come from the landing zone's GitHub environment variables (decision 0040). `scripts/env.sh` sets them as
`TF_VAR_*`, adds `commit` and `image_tag` (both the commit SHA), and looks up the gateway and memory IDs by name
first (decision 0060). A deploy creates the image repositories, pushes the arm64 images, applies, cuts a version of
each prompt and re-syncs the knowledge base. Prod's deploy job is wired but switched off.
`gateway-tools.json` is generated (`just generate`); `just check` fails if it's stale.

```bash
just check   # fmt and validate
just test    # terraform test with mocked providers, no AWS needed
just plan    # pipeline only: needs the vended plan role and variables
```

To run the landing zone's Checkov checks locally, with a checkout of euginevd/landing-zones beside this repo:

```bash
uvx --from checkov==3.4.15 checkov -d infra --config-file infra/.checkov.yaml \
  --external-checks-dir ../landing-zones/policies/checkov --skip-download
```

## Adding an IAM role

Every role goes through the landing zone's [app-role module](https://github.com/euginevd/landing-zones/tree/main/modules/aws/app-role) (decision 0080). It names the role `amla-<env>-<name>` and attaches the account's permissions boundary, which the landing zone creates and hands over as `PERMISSIONS_BOUNDARY_ARN`. The deploy role can't create any other kind of role, so a hand-written `aws_iam_role` would fail at apply. `just check` fails it first, with a message pointing here.

```bash
just new-role report-export lambda   # writes infra/role-report-export.tf
```

That gives you:

```hcl
module "role_report_export" {
  source                   = "git::https://github.com/euginevd/landing-zones.git//modules/aws/app-role?ref=<the commit roles.tf uses>"
  prefix                   = local.name
  name                     = "report-export"
  permissions_boundary_arn = module.vended.permissions_boundary_arn
  assume_role_policy       = jsonencode({ ... lambda.amazonaws.com ... })
  inline_policies          = { report-export = jsonencode({ ... }) }
}
```

Replace the example policy with only the actions and resources the role needs, and use `module.role_report_export.arn` where the role is wanted. For a role that sits with the app's other services, add an entry to `local.app_roles` in `roles.tf` instead.

What gets refused, by `just check`, the module and the landing zone:

- a raw `aws_iam_role`, or a module call without `prefix = local.name` and `permissions_boundary_arn = module.vended.permissions_boundary_arn`
- AdministratorAccess, PowerUserAccess, IAMFullAccess or job-function policies
- any policy that allows `*` on `*`
- anything the boundary leaves out: IAM changes, assuming other roles, or resources outside the account. If a role really needs more, ask the platform team in an issue on landing-zones.
