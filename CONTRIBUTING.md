# Contributing

The rules for people and AI coding agents are the same, and they're in [AGENTS.md](AGENTS.md). This is the short version.

1. Every change starts from an issue, except a typo. Use the issue templates; a bug says how to reproduce it.
2. Branch from `main`, keep the branch short-lived, and keep the change to one piece of work.
3. Run the checks for what you changed:
   ```sh
   just check   # lint, format, types, generated files, terraform fmt and validate
   just test    # pytest, the web app's tests and terraform test
   just eval    # needed for any agent, prompt, tool, policy, schema or workflow change
   just check-python  # the Python checks and pytest alone, with no Terraform or Node
   ```
4. Open a pull request that says `Closes #n`, fill in the template, and paste the check output. Pull requests are squash merged, and the branch is deleted after.
5. [CODEOWNERS](.github/CODEOWNERS) decides who reviews.

## Rules worth knowing

- Never edit `docs/intent.md` without an issue and the owner's approval.
- An agent never lodges a report, closes an alert or contacts a customer. An analyst makes every decision.
- Synthetic data only. No real customers, accounts or alerts.
- Accounts, networks and the permissions boundary come from [landing-zones](https://github.com/euginevd/landing-zones). Ask for them there, and don't build them here. IAM roles and agent workload identities are built here, through the app-role module (`just new-role`), inside that boundary.
- No secrets, state, `.tfvars` or real account IDs in the repo.
- Commits and pull requests carry the human author only, with no AI co-author or "Generated with" lines.
- A fix adds a line to [docs/lessons.md](docs/lessons.md); a user-facing change adds a line to [CHANGELOG.md](CHANGELOG.md).
