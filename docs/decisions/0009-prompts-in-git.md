# 0009. Prompts in Git

- Area: Build
- Date: 2026-12-19

## Context

Prompt Management keeps numbered versions, but its console allows edits that bypass review.

## Decision

Git is the master copy. The pipeline publishes prompts to Bedrock Prompt Management. No console edits.

## Why

Change control and approvals already live in Git.

## Consequences

A prompt change is a pull request with passing evals and a model owner review (CODEOWNERS).

## Status

Accepted
