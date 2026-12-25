# 0097. Docs layout follows the spec's tabs

**Status:** Superseded by [0123](../0123-docs.md), 25 December 2026. Accepted 21 December 2026.

## Context

The spec document is now laid out as TOGAF tabs (Context, Vision, Business, Data, Application, Technology, Security, Assurance, Delivery, Operations, Decisions, Glossary), with a repo map at the top of Context saying where each lands. The repo still had the old tab names (`spec/agents.md`, `spec/platform.md`) and no copy of Context, Business or Delivery.

## Decision

docs/ follows the repo map one to one. `spec/agents.md` becomes `spec/application.md` and `spec/platform.md` becomes `spec/technology.md`; `context.md`, `delivery.md` and `spec/business.md` are new copies of their tabs. The map is in `context.md` and `docs/README.md`, and `tests/docs/test_docs.py` fails if a mapped file is missing or the two maps disagree. Repo-only pages (roadmap, system card, lessons, dependencies, guides, drills, releases) stay as they are.

## Implications

- One name per area across the spec, the repo and reviews. Older records and code comments still say "Platform" and "Agents"; read them as Technology and Application.
- A tab rename is now a docs change with a test, not a drift someone has to notice.
