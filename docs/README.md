# Docs

The docs follow [Diátaxis](https://diataxis.fr/), as in [landing-zones](https://github.com/euginevd/landing-zones/blob/main/docs/README.md): each page is one type, so you know what you'll get before you open it.

| Type | For | Where |
| --- | --- | --- |
| How-to | Getting a job done | [Taking it to production](guides/production.md), [runbooks](runbooks/README.md), [tipping-off tabletop](runbooks/tabletop-tipping-off.md) |
| Reference | Looking something up | [System card](system-card.md), [context](context.md), [specs](spec/), [dependencies](spec/dependencies.md), [roadmap](roadmap.md), [glossary](glossary.md), [control status](guides/assurance-status.md), [evaluation](guides/evaluation.md), [regulatory alignment](guides/regulatory.md), [recovery acceptance criteria](guides/recovery.md), [drill records](drills/README.md) |
| Explanation | Understanding why | [Journey](journey/README.md) from idea to switch-off, [intent](intent.md), [delivery](delivery.md), [decision records](decisions/README.md), [buy before build comparison](buy-before-build.md), [lessons](lessons.md) |

## Conventions

- No front matter: GitHub shows it as a table at the top of the page. Owners come from [CODEOWNERS](../.github/CODEOWNERS) and the index tables, and review history from git.
- One template per type: [runbook](runbooks/template.md), [decision record](decisions/template.md) and [drill record](drills/README.md#record-format).
- Intent and the spec started as exports of the spec document. The copies here are the ones kept current, so change them here, by pull request. A design change starts in the spec document, goes on its Changes tab, and reaches these files in the same pull request as the code.
- Short kebab-case file names, plain Australian English, one idea per page. Link to the page that owns a fact instead of repeating it.
- The root README follows the outline shared with landing-zones: title and pitch, the problem, how it works, a working example, architecture, security, operations, run it locally, status and evidence, repository map, companion projects. It reads top to bottom, and long reference tables sit in collapsible sections. Test and evaluation counts are written by `scripts/readme_counts.py` and checked by `just check`, never typed by hand.

## Repo map

Where each tab of the spec document lands, the same map as the top of [context.md](context.md) (decision 0097).

| Tab | File | Feeds |
| --- | --- | --- |
| Context | [context.md](context.md) | Reference only |
| Vision | [intent.md](intent.md) | README pitch and scope |
| Business | [spec/business.md](spec/business.md) | Analyst step and the stub case system |
| Data | [spec/data.md](spec/data.md) | `schemas/`, the `data/` generator, masking in `app/shared/` |
| Application | [spec/application.md](spec/application.md) | `app/agents/`, `app/workflow/`, `app/tools/` |
| Technology | [spec/technology.md](spec/technology.md) | `infra/`, `flags/`, `.github/workflows/` |
| Security | [spec/security.md](spec/security.md) | `policies/` and the threat model |
| Assurance | [spec/assurance.md](spec/assurance.md) | `evals/` and `tests/` |
| Delivery | [delivery.md](delivery.md) | Build order and README |
| Operations | [spec/operations.md](spec/operations.md) | [runbooks/](runbooks/README.md), dashboards and alarms |
| Decisions | [decisions/](decisions/README.md), one `NNNN-short-title.md` per decision | Reference only |
| Glossary | [glossary.md](glossary.md) | Reference only |

Repo only, with no tab: the [journey](journey/README.md), [roadmap](roadmap.md), [system card](system-card.md), [lessons](lessons.md), [buy before build comparison](buy-before-build.md), [dependencies](spec/dependencies.md), [guides](guides/README.md), [drill records](drills/README.md) and [releases](../releases/README.md).
