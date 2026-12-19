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
| `settings/<env>.yaml` | Deploy flags and the settings that differ by environment. No secrets |

Inputs come from the landing zone's GitHub environment variables (decision 0040). The pipeline sets them as
`TF_VAR_*`, adds `commit`, and looks up the gateway and memory IDs by name first (decision 0060).

```bash
just check   # fmt and validate
just test    # terraform test with mocked providers, no AWS needed
```
