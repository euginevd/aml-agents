# 0087. Setup hash: one fingerprint per release version

**Status:** Superseded by [0114](../0114-releases.md), 25 December 2026. Accepted 20 December 2026.

## Context

Prompts carry a hash in agent.yaml, but the agents' behaviour also depends on the Gateway's tool schemas, the Cedar policies, each guardrail profile, the pinned models and the limits in flags/. Any of those could change under the same release version, so an eval result, a sign-off or an audit line naming a version didn't say for sure what had been tested and approved. Nothing noticed a limit edited in AppConfig outside a release either.

## Decision

1. The release version is the repo's, in `pyproject.toml` (semantic versioning, as in CHANGELOG.md).
2. `aml_shared.setup` computes one setup hash over each input that shapes behaviour, hashed on its own so a change names itself: every agent.yaml (model ID and settings, prompt hash, tools, limits, guardrail), `infra/gateway-tools.json`, `infra/gateway-policies.json`, the Cedar the tools Lambda checks (`policies/cedar/`), each guardrail profile (`policies/guardrails/`), and the number flags in `flags/definitions.yaml` resolved per environment. YAML and JSON are hashed parsed, so comments and key order don't count; Cedar is hashed as text.
3. `releases/setup-hashes.json` pins one hash per version, for good. `just check` runs `scripts/setup_hash.py`, which fails when the checkout's hash differs from its version's pin and names what changed. `just setup-hash` pins a new version and refuses to rewrite a pinned one, so the only way through is a version bump.
4. The pipeline stamps the release on the workflow (`AML_SETUP`: the released hash, the digest of every input but the limits, and the limits table) and tags every resource `setup-hash`. Plan and deploy refuse a checkout that fails the check.
5. On every run the package step recomputes the setup hash from the stamp and the limits AppConfig serves now, and emits `SetupDrift`. Any drift in five minutes raises the `setup-drift` alarm to the alarms topic.

## Alternatives

- Hash the files' bytes in Terraform with `filesha256`: no Python in the deploy job, but a comment edit would need a version bump, and the workflow couldn't recompute the limits part at run time.
- A version per agent in agent.yaml: shared inputs like the Cedar policies would need all six bumped together, and a release is approved as one system.

## Implications

- Every behaviour change, however small, is a version bump, a `uv lock`, a pin and a CHANGELOG line. Two pull requests that both bump the version conflict in the pin file, which is the point.
- The drift alarm catches a limit changed in AppConfig outside a release and a workflow stamped from another release. It can't see a console edit to a guardrail, a Cedar policy or a runtime: those show as Terraform drift in the next plan.
- The kill switch and other boolean flags aren't in the hash, so switching agents off is never drift.
