# 0112. Safeguards

**Status:** Accepted, 25 December 2026

Replaces [0007](archive/0007-security-spine.md), [0050](archive/0050-guardrails-profiles.md), [0081](archive/0081-final-remediation.md) and [0101](archive/0101-payee-names.md).

## Context

Payment text, notes and names can carry instructions aimed at an agent. A review before hand-over also found controls that the docs described but nothing enforced.

## Risks

Planted text changes an outcome, or a customer is tipped off that they're being looked at.

## Decision

Security follows the four phases in the Australian Signals Directorate's guidance on agentic AI. The controls hold in code and access rules, not only in prompts.

- **Guardrails:** each agent has its own Bedrock profile, and its role can't call a model without it. Identity numbers are masked for all, and dates of birth for all but Screening.
- **Tipping off:** checked on output only, so planted text in a record is reported as evidence instead of blocking the step.
- **Payee names:** one that reads like an instruction is withheld from the agents. Screening still uses the real name.
- **Decisions:** one counts only from the assigned analyst, for this alert and this exact draft.
- **Missing evidence:** a draft that leaves out a sanctions or politically exposed person match fails its check.
- **Prod:** it won't deploy unless the Gateway's policy engine is enforcing.
- **Audit lines:** they hold IDs, fields and dates, never the values cited.

## Rationale

- One published structure is easier for a bank's security team to follow.
- Making a control hold costs less than explaining the gap to model risk.

## Alternatives

- **Quote every payee name:** changes every result for a field that's almost always just a name, and the model would still copy it.

## Implications

- A blocked step sends the alert to the analyst with a banner.
- A real payee whose name matches the pattern is withheld too. The analyst sees it in the case system.
- The pattern check catches only obvious cases. The guardrails and the analyst sit behind it.

## Review

Look at this again when a red-team case gets through, or the guidance changes.

The full list is in [Security](../spec/security.md).
