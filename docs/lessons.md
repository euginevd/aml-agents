# Lessons learned

Things that went wrong or surprised us, so the next person or agent doesn't repeat them. Newest first. Each fix adds a line here in the same pull request, and a test that catches it where one can.

## 2026-12-22: Windows

- Tests that only ran on Linux hid three Windows faults: paths written with backslashes into the evidence pack and the eval report, `bash` resolving to WSL's, and files read in the system code page. Write repo paths with `as_posix()`, find Git Bash explicitly, and read text as UTF-8.

## 2026-12-22: payee names

- List every field an outsider can type, not just the ones that look like notes. Payee names weren't quoted or red-teamed, and agents copy names into findings word for word, so a planted instruction reached the draft. Two red-team cases now plant text there.

## 2026-12-20: README

- Test counts typed into the README by hand fell behind (it said 570 pytest; there are 572). `scripts/readme_counts.py` now writes them and `just check` fails when they drift.

## 2026-12-20: docs alignment

- GitHub renders YAML front matter as a table at the top of the page. Keep owners in CODEOWNERS and index tables, and dates in git, as landing-zones does; a test now refuses front matter.
- CODEOWNERS must name real users or teams. Placeholder teams like `@bank/...` make GitHub flag the file and request nobody; put the bank team in a comment instead.

## 2026-12-20: SMR deadlines and holidays

- "Business day" is a legal term. Read its definition before counting: the AML/CTF Act's leaves out public and bank holidays in the place concerned, and the NSW bank holiday is not a public holiday.
- Don't infer a legal category from arithmetic. Reading terrorism financing off a 24-hour window meant a mis-set deadline also hid the category; a flag from the system that knows keeps them apart.
- Count days on the local calendar. A UTC date is a different day in Sydney for ten or eleven hours of every day.

## 2026-12-20: intake edge cases

- An ID made inside a retried step isn't an ID. Take it from something the retry can't change, like the execution name.
- DynamoDB's TTL is housekeeping, not expiry. A condition that matters must read the expiry itself.
- A local runner that's kinder than the real thing hides bugs. Ours fell through to a second retrier when the first ran out; Step Functions doesn't.
- A test clock that's weeks after the data makes every deadline look missed. Run local alerts on the day they were raised.

## 2026-12-20: image gap check

- Check model IDs against the provider's model card, not a pattern from an older model. The Claude 5.5 IDs have no `-v1:0` suffix, and every agent and profile had one.
- A deadline rule with two clocks needs two thresholds. One business day of warning means nothing for a 24-hour deadline.
- Structured masking isn't enough while people type into notes. A date of birth in a KYC note went straight past it.

## 2026-12-20: replay, timeouts and token count

- A claim that stops a second run also stops a replay. Intake held the alert's claim and could then fail, and the runbook's new execution ended as a duplicate. When adding a lock, walk every failure after it's taken, and try the runbook against it.
- Check the client's timeout and resends, not just the Lambda's. boto3 gives up after 60 seconds and sends again, whatever the step allows.
- Count what failed work cost. Tokens spent on an answer that failed its checks never came off the budget.

## 2026-12-20: final remediation

- A control that lives only in config can be configured away. Prod would have deployed with the Gateway's policy engine missing or in LOG_ONLY; plan and the pipeline now refuse both.
- A guardrail the code passes is a guardrail the code can drop. Each agent role may now call a model only with its own pinned guardrail version, enforced by IAM.
- "Bound to the draft" has to be checked on our side too. The workflow trusted the case system to match the approval to the draft hash and the assigned analyst; it now refuses a mismatch itself.
- The double drafter dropped a weak sanctions name match from the draft and the Checker didn't notice. Omission needs its own check, not just fact and citation checks.

## 2026-12-20: independent audit

- A fact check is only as strict as its loosest comparison. Matching a cited value as a substring of any list item let $500 pass against $5,000 and an empty value pass against anything. Compare amounts, dates and IDs as whole values; allow a fragment only for a long quoted passage.
- Whatever widens scope needs a check outside the model. Leads only had to cite a finding, so a model could name any customer and the next round would read them. The harness now keeps only leads a tool returned in a structured field that round.
- If the docs say a switch reaches runs already going, every step has to read it. The per-alert-type flags were read only at intake.
- A cap on a list must say what it cut. Findings past 60 and checks not done past 10 were dropped silently, which breaks "nothing fails silently".
- A credential scoped to a step should end with the step, not with a timer. Run grants now get deleted when the round ends; the table's TTL is the backstop.

## 2026-12-19: app roles

- Mocked providers can't tell you a role can't be created. The app made eleven IAM roles, but the vended deploy role had PowerUserAccess, which leaves out IAM, so the first real apply would have failed on every one. Check what the deploy role may do whenever the Terraform adds a resource type; `infra/scripts/check_roles.py` now holds every role to the app-role module.

## 2026-12-19: AgentCore blocks

- A record that says "the platform enforces it" needs a resource behind it. The Cedar policy's comments said AgentCore Policy enforced it at the Gateway, but no engine was ever attached. Check each named service against the Terraform before trusting the docs.
- Online evaluation reads spans, and an agent emits none unless something exports them. Strands traced every call into nothing until the image ran under `opentelemetry-instrument`.
