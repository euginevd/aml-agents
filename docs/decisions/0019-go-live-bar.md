# 0019. Go-live bar

**Status:** Accepted, 19 December 2026

## Context

Without a written bar, go-live becomes a matter of opinion.

## Decision

The golden set meets every Assurance 2 bar before shadow; 80% live match with analysts in shadow before assisted.

## Rationale

A clear, testable gate.

## Implications

evals/run.sh exits non-zero on any missed bar, which stops the deploy.
