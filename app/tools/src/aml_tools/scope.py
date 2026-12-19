"""What a tool call may touch: the parties and accounts on the alert, plus leads raised in this run.

A customer lead brings that customer's accounts into scope, so the money can be followed to accounts the money
reaches (decision 0048). The workflow builds the scope; the tools and the Cedar policy enforce it.
"""

from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class Scope:
    alert_id: str
    analyst_id: str
    trace_id: str
    customers: frozenset[str] = field(default_factory=frozenset)
    accounts: frozenset[str] = field(default_factory=frozenset)

    def with_leads(self, customers: set[str], accounts: set[str]) -> "Scope":
        return replace(self, customers=self.customers | customers, accounts=self.accounts | accounts)

    def has_customer(self, customer_id: str) -> bool:
        return customer_id in self.customers

    def has_account(self, account_id: str) -> bool:
        return account_id in self.accounts

    def headers(self, caller: str) -> dict[str, str]:
        """The analyst's identity rides with each call; the agent sees no more than the analyst could."""
        return {
            "X-On-Behalf-Of": self.analyst_id,
            "X-Agent-Id": caller,
            "X-Trace-Id": self.trace_id,
            "X-Alert-Id": self.alert_id,
        }
