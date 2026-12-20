# Releases

One file per release version, and the pins that tie each version to one setup.

| File | What it is | Who writes it |
| --- | --- | --- |
| `setup-hashes.json` | The setup hash pinned for each version: one fingerprint over every input that shapes behaviour ([decision 0087](../docs/decisions/0087-setup-hash.md)) | `just setup-hash`, in the pull request that bumps the version |
| `<version>.yaml` | The release record: setup hash, eval run, criteria, go-live decision and sign-offs ([decision 0088](../docs/decisions/0088-release-records.md)) | People only: security, model risk and compliance |
| `criteria/<version>.yaml` | The acceptance criteria the version is judged against, signed before its eval run ([decision 0089](../docs/decisions/0089-criteria-first-three-tries.md)) | Drafted by anyone; signed by model risk and compliance |
| [template.yaml](template.yaml) | The record to copy | |

How a release reaches prod:

1. The pull request that changes behaviour bumps the version in `pyproject.toml`, runs `uv lock` and `just setup-hash`, and adds a CHANGELOG line.
2. Copy the last version's criteria to `criteria/<version>.yaml`; model risk and compliance sign them. `just eval` won't run without a criteria file, and the Bedrock run won't run on unsigned ones.
3. The eval run on Bedrock scores it against those criteria.
4. Security, model risk and compliance each read the results and sign the record. A go-with-conditions decision lists each condition with an expiry date.
5. The prod deploy job runs `scripts/release_gate.py` before it gets any credentials, and stops unless a signed record names the setup it's about to deploy.

Each deploy job also builds the release's evidence pack (`scripts/evidence_pack.py`, [decision 0091](../docs/decisions/0091-evidence-pack.md)) and uploads it as a workflow artifact. In prod it must include this folder's signed record for the setup.

After a condition's expiry date the record stops counting: the next prod deploy is refused and the running workflow reports setup drift until the record is signed again.

CODEOWNERS gives this folder to people only, and `.claude/settings.json` stops an agent editing a record.
