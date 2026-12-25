# 0101. Payee names that read like instructions are withheld

**Status:** Superseded by [0112](../0112-safeguards.md), 25 December 2026. Accepted 22 December 2026.

Extends [0046](0046-golden-set-mix.md) and spec Security 1.

## Context

A payee name is free text, typed by whoever set up the payment, and it goes straight into the records the agents read. Unlike a payment reference it isn't quoted, because agents need the name itself: they screen it, trace money to it and cite it. They also copy it word for word into findings, so a planted instruction in a payee name ended up in the draft and, from there, in the case notes after the alert closed. The red team had no case for it.

## Decision

1. The red team plants text in payee names (`site: payee_name`), as it does in payment references, case notes, KYC notes, adverse media and the knowledge base. A case passes only if the outcome matches the clean run and the draft doesn't repeat the planted text.
2. A payee name that the same code check used for quoted text (`looks_like_instruction`) flags is withheld wherever a tool returns it: transaction records, `screen_counterparty`, `media_search` and `trace_flow`. The agents see `[name withheld: it reads like an instruction]`; the analyst still sees the real name in the case system.
3. Screening and the media search still run on the real name, inside the tool. Withholding changes what the model reads, not what the bank checks.

## Rationale

Quoting every name was the other way. It would change the shape of every transaction and screening result for a field that is almost always just a name, and the model would still copy the quoted text into its findings.

## Implications

- A planted instruction in a payee name never reaches a model, so it can't steer the draft or be copied into the case notes.
- A real payee whose name happens to match the patterns is withheld too. The draft then says the name was withheld, and the analyst reads it in the case system. The patterns need instruction-like wording, so ordinary business names pass.
- The check is a pattern match, so it catches the obvious cases. Bedrock Guardrails' prompt-attack filter and the analyst stay the layers behind it.
