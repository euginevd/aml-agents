"""The harness every agent runs in (spec Application 4 and 9).

An agent is its prompt.md, agent.yaml and a little Strands code. This package loads the config, builds the model
(Bedrock on the app's inference profile with the agent's guardrail, or the local model double), enforces the step
limit and token cap, and turns the model's answer into a schema-valid document, asking once more if it isn't.
"""
