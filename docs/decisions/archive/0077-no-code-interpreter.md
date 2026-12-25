# 0077. No AgentCore Code Interpreter

**Status:** Superseded by [0110](../0110-tools.md), 25 December 2026. Accepted 19 December 2026.

## Context

AgentCore Code Interpreter runs model-written code in a sandbox. The Transactions agent could use it for sums, velocity checks and flow tracing.

## Decision

Not used. Those calculations are fixed, tested tools (`transaction_summary`, `trace_flow` and the analytics in app/tools/), called through the Gateway like any other.

## Rationale

A fixed tool gives the same answer every time and is tested once; generated code is new on every run. Transaction records can carry planted instructions (the red-team library tests for this), and running code the model wrote over them gives an injection somewhere to act. Code Interpreter would also be a second way to reach data, outside the Gateway and its Cedar checks.

## Implications

A new calculation means a new tool, with tests and evals, by pull request. If analysts need ad hoc analysis it belongs in their own tools, not the agents'.
