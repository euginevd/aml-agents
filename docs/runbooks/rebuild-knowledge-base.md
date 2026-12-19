---
type: runbook
owner: compliance officer, with on-call engineers
status: current
last-reviewed: 2026-12-19
---

# Rebuild the knowledge base from the repo

## When to use

Retrieval returns stale or wrong guidance, or `knowledge/` changed and the sync didn't run.

## Who runs it

The on-call engineer; the compliance officer owns the content in `knowledge/`.

## Steps

1. Content only changes by pull request to `knowledge/`; the compliance officer reviews it.
2. The deploy publishes the files to the artefacts bucket under `knowledge/` and starts an ingestion job. To rerun
   it by hand: `aws bedrock-agent start-ingestion-job --knowledge-base-id <id> --data-source-id <id>`.
3. If the index is corrupt, delete and recreate it through the pipeline: a pull request that changes the index
   name in `infra/knowledge.tf` makes Terraform replace it, and the next ingestion fills it.

## How to confirm it worked

The ingestion job finishes with no failed documents, and `policy_search` for a typology returns its guide.

## How to undo it

Revert the content pull request and sync again.

## Who to tell

The compliance officer.
