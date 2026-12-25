# 0069. Policy checks shipped switched off

**Status:** Superseded by [0115](../0115-pipeline.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec asks for these gates in the pipeline; the brief asks for them built but off.

## Decision

The landing zone's checks are built here and shipped as .disabled workflows, the way the landing zone ships its own: policy (Checkov with the CKV_LZ checks on infra/, and OPA guardrails GR-01 to GR-09 plus Checkov on a plan of the first environment, using the landing zone's policies at a pinned commit), security (trivy, gitleaks, semgrep) and workflows (actionlint, zizmor). Renaming a file switches it on. infra/.checkov.yaml lists each skipped check with its reason.

## Rationale

Closest to the brief and to the landing zone's own switched-off checks.

## Implications

Checkov 3.4.15 with the CKV_LZ checks passes infra/ cleanly (307 checks). Running it found two real gaps, now fixed: the Lambdas traced to X-Ray without permission to write traces, and the deadline watch and stubs ran outside the VPC. The skips that remain are the landing zone's own (S3 access logs, lifecycle, events, key policies, tags from default_tags), container images (code signing), synchronous Lambdas (DLQs), customer data in Step Functions logs, and the private stub API, whose access logs need an account-wide API Gateway role the landing zone owns. The semgrep image is pinned by tag, as the landing zone does.
