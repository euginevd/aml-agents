# Changelog

One entry per build phase, newest first. The build order is in [docs/decisions/0038-build-order.md](docs/decisions/0038-build-order.md).

## Phase 1: docs, 19 December 2026

Done:

- [docs/intent.md](docs/intent.md) from the spec's Overview tab, with the drawn diagrams redone in Mermaid.
- [docs/spec/](docs/spec/), one file per tab: agents, data, platform, security, assurance and operations.
- [docs/decisions/](docs/decisions/README.md): 36 records from the Decisions tab, the open question on an AUSTRAC API, and two made during the build (build order with local exit tests, and a local model double for evals).
- `just check`, `just test` and `just eval` wired; a docs test checks every record and every relative link.

Next: phase 2, contracts. JSON Schemas for the handoffs and the SMR, OpenAPI specs for each stub, the intake event and the AppConfig flag definitions.
