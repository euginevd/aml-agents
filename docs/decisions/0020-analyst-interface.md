# 0020. Analyst interface

- Area: Delivery
- Date: 2026-12-19

## Context

Analysts already live in the case system. A second tool would split the record.

## Decision

Inside the bank's case management system: a draft and evidence panel on the alert. The repo ships a small stub case system as a web app (alert list, alert view, draft and evidence panel, approve or reject), behind the same API a real system such as Actimize or Fenergo would sit behind.

## Why

Analysts stay in one tool, and the case system stays the record.

## Consequences

stubs/case-system/ is a React and TypeScript app with an OpenAPI contract a real case system adapter would implement.

## Status

Accepted
