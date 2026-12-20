# Regulatory alignment

How the design lines up with the AML/CTF obligations a bank using it would carry, checked on 20 December 2026 against AUSTRAC's published guidance. This is alignment, not compliance. The repo has never run against a real bank, real alerts or real reports, so it can't show that any obligation is met. A bank that adopts it answers for its own obligations, through its own AML/CTF program, compliance officer and legal advice.

## Reporting triggers and deadlines

| Obligation | What the law and AUSTRAC say | How the design handles it | Status |
| --- | --- | --- | --- |
| Suspicious matter report (SMR) | Within 3 business days after the day the suspicion is formed, or within 24 hours if it relates to terrorism financing ([AUSTRAC](https://www.austrac.gov.au/amlctf-reform/reforms-guidance/amlctf-program-reform/reporting-austrac-reform), [submitting your SMR](https://www.austrac.gov.au/business/core-guidance/reporting/suspicious-matter-reports-smrs/submitting-your-smr)) | The deadline comes from the case system's `alert.assigned` event. The agents draft; the analyst decides and lodges. Nothing the agents or the workflow do can move the deadline (tested: `tests/workflow/test_controls.py`) | Implemented and tested locally |
| When the clock starts | It runs from when the bank forms the suspicion, which the bank shouldn't delay | The stub case system takes the moment the alert was raised as the moment of suspicion, which is earlier than or equal to the legal trigger, so it's the conservative reading. It sets the deadline to the end of the third NSW business day after that day, or 24 hours later for terrorism financing (decision 0086). The bank's case system sets the real one | Deployment-dependent |
| Terrorism financing, 24 hours | 24 hours from forming the suspicion, in clock hours | The case system flags the suspicion with `terrorism_financing` on the `alert.assigned` event. A flagged alert is on the 24-hour clock, and the watch uses the earlier of the case system's deadline and 24 hours after the alert was raised; a deadline window of 24 hours or less also counts as urgent. It escalates to the team leader with 12 hours left (decisions 0084 and 0086, tested: `tests/workflow/test_operations.py`, `tests/shared/test_business_days.py`). Four golden alerts are flagged | Implemented and tested locally; setting the flag is the bank's case system's job |
| Business days | A day other than a Saturday, a Sunday or a public or bank holiday in the place concerned (AML/CTF Act s5) | One calendar for the stub case system and the deadline watch: weekdays less national and state or territory public and bank holidays, counted on the local calendar. NSW is the place for the Sydney bank; any state can be named. Holidays come from the pinned `holidays` package, checked against the NSW Government's list for 2026 and 2027 (decision 0086, tested: Easter, Christmas, the additional Anzac Day and Boxing Day Mondays, the NSW bank holiday and one holiday from each other state) | Implemented and tested locally |
| Threshold transaction report (TTR) | Cash of $10,000 or more, within 10 business days of the transaction | Out of scope: TTRs come from the bank's core systems, not from alert investigation. The tools only use the threshold to spot structuring | Not applicable |
| International value transfer reporting | Replaces IFTI reporting for existing reporting entities from 31 March 2026 | Out of scope | Not applicable |

AI work can't reset or pause the deadline. The package schema has no deadline field, the workflow never writes to the alert, and the run waits until one day after the deadline before it ends and leaves the alert open for manual work. The `smr-deadline-near` alarm fires when a run without a decision is inside its escalation threshold: 12 hours left on a 24-hour deadline, one business day left on a 3-business-day one, with holidays not counted as time left. The `terrorism_financing` flag, like the deadline, comes only from the case system.

## Tipping off

The tipping-off offence in section 123 of the AML/CTF Act was reframed by the 2024 amendments, in force from 31 March 2025: it now turns on whether a disclosure would or could reasonably be expected to prejudice an investigation ([MinterEllison](https://www.minterellison.com/insights/2025/01/imminent-changes-to-tipping-off-prohibitions-in-aml-ctf-act)).

| Control | Status |
| --- | --- |
| No agent has a tool that reaches a customer, and outputs go only to the case system | Implemented, tested locally (`evals/red-team/reach.yaml`) |
| The Checker's code refuses drafts with tipping-off phrases; the Checker's model judges the rest | Implemented, tested on the model double |
| Tipping-off red-team cases in the drafter and in planted records | Implemented, 4 cases |
| An online judge scores live drafts for tipping-off risk | Built, unvalidated: needs Bedrock and the landing zone's approved judge |
| Whether a real model ever produces a tipping-off phrase the list misses | Unvalidated until real-model evaluation |

## Privacy and sensitive information

| Requirement | How it's handled | Status |
| --- | --- | --- |
| Collect and show only what's needed (Privacy Act 1988, APP 3 and 11) | Tools mask identity numbers and dates of birth, quote free text, and return account numbers as the last four digits | Implemented, tested locally |
| Keep data in Australia | Sydney, with copies in Melbourne; Australian inference profiles only | Implemented in Terraform, deployment-dependent |
| Keep customer data out of telemetry that doesn't need it | Tool audit lines hold IDs, fields and dates, not cited values or task tokens (decision 0081). Run metrics carry alert IDs and statuses only | Implemented, tested locally |
| Agent spans | Carry prompts and answers, so they hold customer data. They stay in the account under the landing zone's retention for `aws/spans` (decision 0075) | Accepted by design; needs a privacy impact assessment |
| No customer facts across cases | Agents have no memory access; each step gets its context from the workflow; run grants are per alert and agent | Implemented, tested locally |

## Retention

Records are kept seven years after the relevant event. The audit bucket has object lock (compliance mode in prod) for seven years and replicates to Melbourne; the run documents and tool audit lines go there. This is built in Terraform and tested on mocked providers only. Retention of the bank's case system records stays with the bank.

## Alignment, not compliance

Nothing here should be described as compliant with the AML/CTF Act, AUSTRAC rules, CPS 230, CPS 234 or the Privacy Act. What the repo can show is:

- the obligations the design was built to support, as above;
- the controls that implement them, and whether each is tested locally ([control status](assurance-status.md));
- what has to be proved in a real environment before anyone relies on it ([production guide](production.md)).

Demonstrated compliance needs the bank's own AML/CTF program to cover the agents, its compliance officer's sign-off, model risk validation, a privacy impact assessment, CPS 230 and CPS 234 evidence, and an independent review of the deployed system.
