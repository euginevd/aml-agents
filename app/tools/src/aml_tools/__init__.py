"""The tools the agents and the workflow call, as AgentCore Gateway targets.

Every tool is read only, scoped to the alert and the leads raised in this run, checked against the Cedar policy
outside the model, and returns masked data with free text quoted. No tool closes, approves or lodges.
"""
