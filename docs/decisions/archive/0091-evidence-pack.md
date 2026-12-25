# 0091. Evidence pack per release

**Status:** Superseded by [0114](../0114-releases.md), 25 December 2026. Accepted 20 December 2026.

## Context

Model risk and auditors need the same set of documents for every release: what the system is, what it's made of, what threatens it, what controls it, how it scored and who signed. They were spread across the repo, the eval run's artifact and people's heads, and the security spec promised the pipeline would publish the asset register with each release, which it didn't. The repo is also the master copy of material a bank keeps private: guardrail patterns and prompts tell an attacker what gets through.

## Decision

1. `scripts/evidence_pack.py` builds one pack per release from the repo and the run's eval report: the [system card](../../system-card.md) (new), an agent register generated from every agent.yaml and guardrail profile, the threat model (the security spec), the Cedar policies, a summary of the eval and red-team results with the report's hash, the acceptance criteria, the drill records, the setup hash with each input's hash, and the release record. A manifest lists every file's sha256 and the setup hash.
2. Names only: guardrails appear as their profile name, filter types, PII entity types, regex names and denied topic names; prompts as file, version and sha256. Never a pattern, topic definition, example or prompt text. Per-alert reasons stay in the eval run's own artifact.
3. The pack is named for its version and setup hash, so one release means one pack. It refuses a failed eval run.
4. Every deploy job builds and uploads it as a workflow artifact (`evidence-pack-<env>`, kept 90 days) before it gets credentials. The prod job adds `--require-record`, so a prod pack always carries the signed record whose setup hash matches its own.

## Alternatives

- Upload the whole repo snapshot: simple, but it would carry guardrail patterns and prompts to everyone with artifact access.
- Build the pack in the evals job: it wouldn't know which environment or record it was for.

## Implications

- The security spec's asset register is now real: it's the pack's `agent-register.json`.
- Workflow artifacts last at most 90 days. The seven-year record is the audit bucket; copying the pack there is the bank's records team's call, and an ask for the landing zone, not built here.
- Because the pack holds no patterns or prompt text, a reviewer who needs them reads them in the repo with the right access.
