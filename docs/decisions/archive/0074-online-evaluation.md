# 0074. Online evaluation with AgentCore Evaluations

**Status:** Superseded by [0113](../0113-evaluation.md), 25 December 2026. Accepted 19 December 2026.

## Context

Decision 0018 asks for online evals on live traffic, and Platform 1 names AgentCore Evaluations. The build only has the deploy gate (`just eval`, decision 0057), which proves a release before it ships and says nothing about drift afterwards. Decision 0064 left online evaluation for later, pending a judge the model owner agrees to.

## Decision

AgentCore Evaluations scores a sample of the six runtimes' traces in each environment, beside the deploy gate, never in place of it. One online evaluation configuration per environment reads the runtimes' log groups and spans (`amla_<env>_<agent>.DEFAULT`). Judges, listed in evals/online/evaluators.yaml: the built-in Correctness, Faithfulness, Tool Selection Accuracy and Tool Parameter Accuracy, plus our own tipping-off judge, which reuses the gate's tipping-off rubric and runs on the Opus profile in Australia, so it never judges its own model. Dev and test score every trace. Prod scores 10% and ships switched off (`online_evals: false`) until the model risk owner signs off the judges. Scores go to CloudWatch, under /aws/bedrock-agentcore/evaluations/.

## Rationale

Model risk needs evidence after go-live as well as before. The deploy gate stays the only thing that can block a release; online scores catch a model, prompt or data change that slips past it. The tipping-off judge watches the zero-failure bar that matters most to AUSTRAC.

## Implications

The runtimes now export spans (decision 0075), which online evaluation needs. The judges' models must be on the landing zone's approved-model list (GR-13), and Transaction Search must be on in each account. Built-in judges run on a model AWS chooses: the model owner confirms where it runs before prod is switched on. Alarms on scores wait until a week of dev and test results shows their shape. Grounding, completeness and outcome stay in the deploy gate, because they need the golden labels or the source records, which live traffic doesn't carry.
