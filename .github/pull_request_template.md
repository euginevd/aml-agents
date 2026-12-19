## What and why

<!-- What this changes, and the issue it comes from. -->

Closes #

## Checks

- [ ] `just check` passes
- [ ] `just test` passes
- [ ] `just eval` passes if I touched an agent, prompt, tool, policy, schema or the workflow
- [ ] Synthetic data only; no secrets, state, `.tfvars` or real identifiers
- [ ] If this adds or changes an IAM role: it goes through the app-role module (`just new-role`), with only the actions it needs
- [ ] Docs, decision records, `docs/lessons.md` and `CHANGELOG.md` updated if the behaviour changed

## Test evidence

<!-- Paste the relevant check, test and eval output. -->
