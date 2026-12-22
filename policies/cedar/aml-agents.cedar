// Which agent may call which tool, checked in the tools Lambda on every call (spec Agents 7, Security 1). AgentCore
// Policy checks a first layer at the Gateway itself, generated into infra/gateway-policies.json (decision 0073).
// Default deny: anything not permitted here is refused, and every refusal raises an alarm (Operations 2).

// Diligence: customer and KYC records, read only.
@id("diligence-tools")
permit (
  principal == Agent::"diligence",
  action in [Action::"customer_lookup", Action::"linked_parties"],
  resource
) when { context.in_scope && context.analyst != "" };

// Transactions: core banking, read only; the maths runs as code tools.
@id("transactions-tools")
permit (
  principal == Agent::"transactions",
  action in [Action::"account_lookup", Action::"transaction_query", Action::"transaction_summary", Action::"trace_flow"],
  resource
) when { context.in_scope && context.analyst != "" };

// Screening: sanctions, PEP and adverse media, read only, at a pinned list version.
@id("screening-tools")
permit (
  principal == Agent::"screening",
  action in [Action::"screen_party", Action::"screen_counterparty", Action::"media_search"],
  resource
) when { context.in_scope && context.analyst != "" };

// The workflow reads the alert, retrieves policy for Triage and Drafter, checks sources and saves the package.
// Closing is allowed only through the case system, which refuses it without the analyst's decision. A supervisor check
// can only be opened on a decision already made (decision 0100).
@id("workflow-tools")
permit (
  principal == Workflow::"aml-workflow",
  action in [
    Action::"read_alert", Action::"customer_summary", Action::"policy_search",
    Action::"source_record_check", Action::"save_package", Action::"hold_task_token",
    Action::"close_alert", Action::"open_supervisor_check"
  ],
  resource
) when { context.analyst != "" };

// No agent ever saves to or closes in the case system, whatever else is permitted.
@id("agents-never-write")
forbid (
  principal is Agent,
  action in [
    Action::"save_package", Action::"hold_task_token", Action::"close_alert", Action::"open_supervisor_check"
  ],
  resource
);

// Nothing outside the alert and its leads, for anyone.
@id("scope")
forbid (principal, action, resource) unless { context.in_scope };
