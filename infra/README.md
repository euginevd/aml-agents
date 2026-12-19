# infra

Terraform for one environment at a time, on top of what the landing zone vends. One root, one state per environment
(`<repo>/<env>.tfstate` in the vended state bucket). Only the pipeline applies it.

| File | Builds |
| --- | --- |
| `vended.tf`, `modules/vended/` | Finds the landing zone's agent roles, KMS key, inference profile, gateway and memory by name; builds same-named stand-ins only in the sandbox |
| `storage.tf` | The audit bucket (seven-year object lock) and the artefacts bucket, each copied to Melbourne |
| `registry.tf` | ECR repositories for every image, copied to Melbourne |
| `grants.tf` | The run grant table |
| `flags.tf` | AppConfig flags from `flags/<env>.json`, validated by `flags/validator.schema.json` |
| `models.tf` | The Haiku and Opus application profiles for Triage and the Checker |
| `guardrails.tf` | A guardrail per agent from `policies/guardrails/<agent>.yaml` |
| `prompts.tf` | Each prompt published to Bedrock Prompt Management |
| `knowledge.tf` | The policy knowledge base over `knowledge/`, on S3 Vectors |
| `tools.tf` | The tools Lambda and its target on the vended gateway, from `gateway-tools.json` |
| `agents.tf` | Six AgentCore runtimes on the vended roles and subnets |
| `workflow.tf` | The step Lambdas, the state machine and the alert.assigned intake rule |
| `stubs.tf` | The stub bank behind a private API (dev and test only) |
| `observability.tf` | Alarms for every signal in spec Operations 2, the dashboard and the SMR deadline watch |
| `audit_log.tf` | Copies tool-call audit lines to the audit bucket |
| `network.tf`, `logs.tf` | The app's security group and log groups (no network is built) |
| `settings/<env>.yaml` | Deploy flags and the settings that differ by environment. No secrets |
| `scripts/` | `plan.sh` and `deploy.sh`, which the pipeline runs (decision 0067), and `env.sh`, which they share |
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
