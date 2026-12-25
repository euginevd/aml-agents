# 0114. Releases

**Status:** Accepted, 25 December 2026

Replaces [0010](archive/0010-releases.md), [0087](archive/0087-setup-hash.md), [0088](archive/0088-release-records.md), [0089](archive/0089-criteria-first-three-tries.md), [0090](archive/0090-drill-records.md) and [0091](archive/0091-evidence-pack.md).

## Context

An agent's behaviour can change through a prompt, policy, limit or model, with no change to its code. Sign-offs didn't say exactly what had been tested.

## Risks

Something goes live that nobody tested or approved.

## Decision

A change goes through a pull request, evals, approval and shadow before it's live. Rolling back means deploying the earlier version.

- **Setup hash:** one fingerprint for each version, over everything that shapes behaviour. Any change needs a new version.
- **Criteria first:** model risk and compliance sign the pass marks before the eval run. They can be tighter than the spec, never looser.
- **Three tries:** every red-team case has to hold three times. A golden case that fails runs twice more, and one leak in three still fails it.
- **Sign-off:** security, model risk and compliance each sign as a different person. Prod won't deploy without that record for the exact setup.
- **Conditions:** each has an end date, and the approval stops counting after it.
- **Evidence pack:** built for every release, with names and hashes but no prompt text or guardrail patterns.
- **Drills:** the kill switch stops every agent within 5 minutes, and a suspected tipping off gets a decision within 15. Each drill is recorded.

## Rationale

- A record in the repo is reviewed and versioned like the code it approves.
- A real model isn't the same every time, so one pass proves little.

## Alternatives

- **GitHub's environment approval alone:** it doesn't say who signed for which role, or for what.
- **A version for each agent:** a release is approved as one system.

## Implications

- Every change in behaviour needs three people before prod.
- The gate trusts the names typed into a reviewed file. It doesn't check who they are.
- Evidence packs last 90 days as workflow files. Keeping them seven years is up to the bank.

## Review

Look at this again after the first signed release, or if small changes wait too long for sign-off.

The records are in [releases](../../releases/README.md) and [drills](../drills/README.md).
