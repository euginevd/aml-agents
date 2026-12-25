# 0110. Tools

**Status:** Accepted, 25 December 2026

Replaces [0048](archive/0048-scope-rule.md), [0049](archive/0049-run-grants.md), [0051](archive/0051-tool-shapes.md), [0054](archive/0054-match-strength.md), [0062](archive/0062-gateway-target.md), [0073](archive/0073-gateway-policy.md), [0077](archive/0077-no-code-interpreter.md) and [0078](archive/0078-no-browser.md).

## Context

Agents need bank records to investigate. Those records can carry planted instructions, and the model can't be trusted to limit itself.

## Risks

A fooled agent reads another customer's records, or acts outside its alert.

## Decision

Agents reach bank systems only through fixed tools behind the vended AgentCore Gateway.

- **Scope:** a call can touch only the alert's customer and accounts, plus leads the workflow accepted. Only the workflow widens scope.
- **Run grant:** a short-lived grant for one agent and one alert goes with each call, added outside the model.
- **Two checks:** AgentCore Policy at the Gateway, then Cedar in the tools Lambda. Both come from one tool list.
- **Screening:** tools take an ID, never a typed name. A name match alone is weak. Escalating needs a matching date of birth, or a sanctions entry in the other party's country.
- **Results:** a failed or refused call comes back in a set format, and the agent records a check not done.

## Rationale

- The agent never holds the keys to its own scope.
- A check enforced by the platform is stronger, and keeping ours means a gap in one doesn't open access.
- A fixed tool gives the same answer every time.

## Alternatives

- **AgentCore Code Interpreter:** model-written code gives planted text somewhere to act.
- **AgentCore Browser:** the open web can't be scoped to an alert, and a search could tip a customer off. News checks use the screening provider instead.

## Implications

- A new calculation needs a new tool, with tests and evals.
- The landing zone has to vend and attach the policy engine. Prod can't deploy without it.
- News coverage is only what the screening provider gives.

## Review

Look at this again if the provider's coverage isn't enough, or analysts keep needing a calculation no tool does.

The tools are in [Application](../spec/application.md).
