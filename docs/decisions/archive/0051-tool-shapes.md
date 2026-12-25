# 0051. Tool shapes and results

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

Agents 7 lists the tools but not their arguments or results.

## Decision

Screening tools take a customer ID, or an account and transaction ID for a counterparty, never a free-text name, so screening can't be pointed outside the alert. Every call returns `{ok, result}` or `{ok: false, error}` with one of: denied_by_policy, out_of_scope, not_visible, not_found, check_not_done, bad_arguments. The source record check compares a cited value with the record as the agents saw it (masked), so a cited `****1234` matches.

## Rationale

Agents 9 wants a failed tool recorded as a check not done, not a crash; Security 1 wants every refusal to raise an alarm. A fixed result shape does both.

## Implications

Each refusal is audited with agent, analyst and trace ID and flagged as an alarm. Agents turn check_not_done and not_visible into `checks_not_done` entries in their findings.
