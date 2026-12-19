# Contributing

Every change starts from an issue, except small fixes such as a typo.

1. Pick or raise an issue.
2. Branch from `main`, keep the branch short-lived, and keep the change to one part of the repo where you can.
3. Open a pull request that says `Closes #n` for each issue it finishes. Pull requests are squash merged, and the branch is deleted after.

## Rules worth knowing

- Never edit `docs/intent.md` without an issue and the owner's approval.
- An agent never lodges a report, closes an alert or contacts a customer. An analyst makes every decision.
- Synthetic data only. No real customers, accounts or alerts.
- Accounts, networks and agent identities come from [landing-zones](https://github.com/euginevd/landing-zones). Ask for them there, and don't build them here.
- No secrets, state, `.tfvars` or real account IDs in the repo.

AI coding agents follow [AGENTS.md](AGENTS.md).
