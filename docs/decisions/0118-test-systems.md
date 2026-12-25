# 0118. Test systems

**Status:** Accepted, 25 December 2026

Replaces [0017](archive/0017-data.md), [0039](archive/0039-local-model-double.md), [0047](archive/0047-stubs-package.md) and [0063](archive/0063-stubs-in-aws.md).

## Context

Dev and test need realistic data, but real AML data can't leave prod. There's no AWS account to test in yet.

## Risks

Real customer data ends up outside prod, or a local pass is taken as proof the model works.

## Decision

Only made-up data is used outside prod. Agents reach bank systems only through read-only tools.

- **Stand-ins:** four bank systems are one Python package, run three ways: inside tests, as a local server, and as Lambda functions in dev and test.
- **Model double:** local tests and evals use a fixed stand-in for the model. It sees only what the real model would, never the answers.
- **In dev and test:** the stand-ins sit behind a private API that only the app's network can reach.
- **Shadow:** the case system stand-in hides a draft until the analyst has decided.

## Rationale

- One version of each stand-in keeps the tests, evals and deployed copies the same.
- The workflow, tools and gates can be tested end to end with no cloud.

## Implications

- A local pass proves the code and controls, not the model's quality.
- The landing zone has to add one network endpoint before dev can run end to end.
- The case system stand-in forgets its state when it restarts, so a run that spans a restart loses its alert.

## Review

Look at this again when dev has an account, or longer runs need the stand-in to keep its state.

The data is in [Data](../spec/data.md).
