# 0093. Judge model per agent

**Status:** Superseded by [0113](../0113-evaluation.md), 25 December 2026. Accepted 21 December 2026.

## Context

One judge, Claude Opus, scored everything, which the spec allowed "where the profile allows". The Checker runs on Opus, so its output was either judged by its own model or, offline, not judged at all: the tipping-off check read the Drafter's draft and the investigators' open questions, not the Checker's verdict. The spec now says Sonnet judges the Checker and Opus the rest (Technology 12).

## Decision

`evals/online/evaluators.yaml` holds one map, agent to judge model: Sonnet for the Checker, Opus for the other five. Both the online and offline judges read it.

- Online: each judge model gets its own copy of the custom judges and its own online evaluation configuration over the runtimes it judges, so the Checker's traces go to a Sonnet tipping-off judge and the rest to an Opus one, each on the app's own profile (decision 0092). AWS's built-in judges run on AWS's own model and stay in both configurations.
- Offline: `PerAgentJudge` routes each agent's text to its judge. The tipping-off scorer now also reads the Checker's verdict reasons, judged by Sonnet. Completeness judges the Drafter's narrative, so Opus. A Bedrock eval run takes `AML_JUDGE_PROFILE_ARN_OPUS` and `AML_JUDGE_PROFILE_ARN_SONNET`.
- A Terraform check and a test fail if any agent has no judge or is judged by its own model family.

## Alternatives

- Judge everything with Sonnet: the four Sonnet agents would then be judged by their own model.

## Implications

- Two online configurations instead of one; the sampling settings apply to both.
- The pipeline's Bedrock eval run needs both judge profile ARNs; it read one before.
- If a new agent runs on Sonnet or Opus, its judge is the other one. A new Haiku agent can use either.
