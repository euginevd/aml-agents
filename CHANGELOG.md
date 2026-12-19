# Changelog

One entry per build phase, newest first. The build order is in [docs/decisions/0038-build-order.md](docs/decisions/0038-build-order.md).

## Phase 2: contracts, 19 December 2026

Done:

- JSON Schemas (2020-12) in [schemas/](schemas/): plan, findings with leads, draft with recommendation, verdict, case package, SMR, intake event and the golden-set label, sharing `common.v1.json`.
- OpenAPI 3.1 files for the four stubs: [case system](stubs/case-system/openapi.yaml), [core banking](stubs/core-banking/openapi.yaml), [customer and KYC](stubs/customer-kyc/openapi.yaml) and [screening](stubs/screening/openapi.yaml).
- Runtime flags in [flags/](flags/definitions.yaml) with types, defaults, ranges and owners, rendered into one AppConfig file per environment plus a validator.
- `aml_shared` with schema loading and canonical hashing; contract tests for every schema rule, each OpenAPI file and the flags.
- Decision records 0040 to 0045, including the landing zone's final interface (vended inputs, vended network, Melbourne copies built here, the dev, test and prod deploy matrix).

Next: phase 3, the seeded synthetic data generator and the stub bank systems and case system web app.

## Phase 1: docs, 19 December 2026

Done:

- [docs/intent.md](docs/intent.md) from the spec's Overview tab, with the drawn diagrams redone in Mermaid.
- [docs/spec/](docs/spec/), one file per tab: agents, data, platform, security, assurance and operations.
- [docs/decisions/](docs/decisions/README.md): 36 records from the Decisions tab, the open question on an AUSTRAC API, and two made during the build (build order with local exit tests, and a local model double for evals).
- `just check`, `just test` and `just eval` wired; a docs test checks every record and every relative link.

Next: phase 2, contracts. JSON Schemas for the handoffs and the SMR, OpenAPI specs for each stub, the intake event and the AppConfig flag definitions.
