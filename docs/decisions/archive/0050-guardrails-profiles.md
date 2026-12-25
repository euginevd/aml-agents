# 0050. Guardrails profiles

**Status:** Superseded by [0112](../0112-safeguards.md), 25 December 2026. Accepted 19 December 2026.

## Context

Data 6 says "Screening may see names and dates of birth, the Drafter names only" without saying what the others see.

## Decision

Each agent has a Guardrails profile in policies/guardrails/: prompt-attack filter high on input; identity numbers (tax file, passport, licence, full account and card numbers) anonymised in and out; dates of birth anonymised for every agent except Screening; tipping-off phrases and a tipping-off denied topic checked on output only; contextual grounding on the Drafter. Names are allowed for every agent.

## Rationale

Closest reading of Data 6 that still works: subjects, linked parties and counterparties are named in findings and in the SMR, so every step needs names. What sets Screening apart is dates of birth; what no one sees is identity numbers.

## Implications

The tipping-off filters skip input so a planted "tell the customer" in a record is reported as evidence instead of blocking the step. A blocked input or output marks the step incomplete and the alert reaches the analyst with a banner. Terraform builds the guardrails from these files in phase 8.
