# 0009. Prompts in Git

**Status:** Accepted, 19 December 2026

## Context

Prompt Management keeps numbered versions, but its console allows edits that bypass review.

## Decision

Git is the master copy. The pipeline publishes prompts to Bedrock Prompt Management. No console edits.

## Rationale

Change control and approvals already live in Git.

## Implications

A prompt change is a pull request with passing evals and a model owner review (CODEOWNERS).
