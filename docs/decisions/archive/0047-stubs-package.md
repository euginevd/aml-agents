# 0047. Stubs package and case system extras

**Status:** Superseded by [0118](../0118-test-systems.md), 25 December 2026. Accepted 19 December 2026.

## Context

Data 2 says each stub is a small API over synthetic data; Overview 5 says shadow analysts never see the drafts until they've decided.

## Decision

The four stubs are one Python package (`aml_stubs`) behind a small router that serves them three ways: in process for tests and evals, as a local server for the web app, and as Lambda handlers when the `stubs` flag deploys them. The case system adds three endpoints the spec implies but doesn't list: assign (which raises the intake event), close (only after the analyst decided to close), and a shadow header that hides the package from the analyst until they've decided.

## Rationale

One implementation keeps the contract tests, the evals and the deployed stubs honest with each other.

## Implications

Core banking and customer and KYC return full account, document and tax file numbers, as a real system would; masking is the tools' job (phase 4). Restricted customers are hidden from analysts without clearance, and so from agents acting for them.
