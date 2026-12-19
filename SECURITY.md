# Security policy

This is a public reference repo for a fictional bank. All its data is synthetic, and it holds no credentials, state or real account IDs.

## Reporting a vulnerability

Please report security problems privately through GitHub's private vulnerability reporting: the **Security** tab, then **Report a vulnerability**. Don't open a public issue.

You'll get an acknowledgement within five working days. If the report is confirmed, the fix goes in through a normal pull request and the advisory is published once it's merged.

## In scope

- A way to make an agent act outside its role, for example lodging a report, closing an alert or calling a tool it wasn't given.
- A prompt injection that changes a draft, or leaks customer data, without the checks catching it.
- A secret, credential, real identifier or real customer data committed to the repo.
- A workflow that could leak a token or run untrusted code.
