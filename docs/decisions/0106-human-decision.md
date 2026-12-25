# 0106. Human decision

**Status:** Accepted, 25 December 2026

Replaces [0004](archive/0004-human-decision.md), [0020](archive/0020-analyst-interface.md) and [0100](archive/0100-fast-approvals.md).

## Context

The AML/CTF Act puts the reporting duty on the bank, which answers for each report through its people. Analysts already work in the case system.

## Risks

An analyst starts accepting drafts unread, and a real suspicion is closed.

## Decision

The analyst approves, closes and lodges. No agent can.

- **Where:** inside the bank's case management system, with a draft and evidence panel on the alert. The repo has a small stand-in behind the same API.
- **Too fast:** an approved report or accepted closure that took less time than reading the draft once goes to a supervisor. The limit is 240 words a minute, and never under 60 seconds. Both figures are *proposed*.
- **No opening time:** it counts as too fast, because nothing shows the draft was read.
- **The supervisor:** never the analyst who decided. They record `sound` or `follow_up`, with a note.

## Rationale

- Accountability to AUSTRAC stays with a person.
- Analysts stay in one tool, and the case system stays the record.
- The check comes after the decision, so it can't delay a deadline.

## Alternatives

- **Hold a fast approval until it's cleared:** puts a queue between the analyst and the deadline.
- **Block the button for a set time:** teaches people to wait, not read.
- **One fixed time for every draft:** too short for a long report, too long for a two-line closure.

## Implications

- No agent has a tool that closes, approves or lodges.
- A bank's case system has to record when a draft was first opened, and give supervisors a queue. The stand-in has no supervisor screen.
- It catches speed, not attention. Someone who opens a draft, waits and clicks still passes.

## Review

Look at this again when compliance confirms the two figures, or supervisors keep finding drafts that weren't read.

The controls are in [Assurance](../spec/assurance.md).
