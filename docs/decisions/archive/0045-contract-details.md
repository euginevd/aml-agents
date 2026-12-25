# 0045. Contract details

**Status:** Superseded by [0107](../0107-workflow.md), 25 December 2026. Accepted 19 December 2026.

## Context

Agents 8 and Platform 11 list what each handoff holds, not its exact shape.

## Decision

Where the spec named a handoff but not its fields: finding IDs are `F-<DIL|TXN|SCR>-<round>-<nn>`; draft sentences carry a `factual` flag and factual ones must cite at least one finding; the Checker's verdict names whether code or the model ran each check; the case package has a status (ready, checker_failed, incomplete, manual) and must carry a banner unless ready; and a `label.v1` schema holds the golden set's labels.

## Rationale

Each choice makes a spec rule checkable by code: a claim without a source can't enter a draft, nothing fails silently, and the scorers take a label and a case package.

## Implications

All schemas are JSON Schema 2020-12 under schemas/, sharing `common.v1.json`. Contract tests check the rules with valid and broken examples.
