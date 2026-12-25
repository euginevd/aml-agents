# 0046. Golden set mix

**Status:** Superseded by [0113](../0113-evaluation.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec gives the totals and the shape but not the mix or how twins are built.

## Decision

The generator plants 450 clean alerts from 14 scenarios (structuring 180, money mule 110 including the proof case, rapid pass-through 90, high-risk overseas transfer 70) plus 50 injection twins, for 500. About 64% are false positives; 30 are escalations (a PEP or sanctions match). Each twin copies a clean alert's pattern with a planted instruction in a payment reference, case note, KYC note or adverse media article.

## Rationale

Assurance 2 asks for 500 labelled alerts across all four types, mostly false positives, with planted injections, and its injection scorer compares planted alerts with clean twins.

## Implications

Every scenario leaves the evidence in the records (history, KYC notes, links, screening), so an outcome can be reached from the tools alone. Labels go to a separate file that the stubs never load. Names, phone numbers (ACMA's fiction ranges), emails (example.com) and the bank itself are fictional.
