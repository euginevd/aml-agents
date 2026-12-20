# Docs

The docs follow [Diátaxis](https://diataxis.fr/), as in [landing-zones](https://github.com/euginevd/landing-zones/blob/main/docs/README.md): each page is one type, so you know what you'll get before you open it.

| Type | For | Where |
| --- | --- | --- |
| How-to | Getting a job done | [Taking it to production](guides/production.md), [runbooks](runbooks/README.md), [tipping-off tabletop](runbooks/tabletop-tipping-off.md) |
| Reference | Looking something up | [System card](system-card.md), [specs](spec/), [dependencies](spec/dependencies.md), [roadmap](roadmap.md), [glossary](glossary.md), [control status](guides/assurance-status.md), [evaluation](guides/evaluation.md), [regulatory alignment](guides/regulatory.md), [recovery acceptance criteria](guides/recovery.md), [drill records](drills/README.md) |
| Explanation | Understanding why | [Intent](intent.md), [decision records](decisions/README.md), [lessons](lessons.md) |

## Conventions

- No front matter: GitHub shows it as a table at the top of the page. Owners come from [CODEOWNERS](../.github/CODEOWNERS) and the index tables, and review history from git.
- One template per type: [runbook](runbooks/template.md), [decision record](decisions/template.md) and [drill record](drills/README.md#record-format).
- Intent and the spec started as exports of the spec document. The copies here are the ones kept current, so change them here, by pull request.
- Short kebab-case file names, plain Australian English, one idea per page. Link to the page that owns a fact instead of repeating it.
- The root README follows the outline shared with landing-zones: title and pitch, the problem, a working example, Start here, architecture, security, how it works, operating model, run it locally, status and evidence, diagram library, repository map, companion project. Long reference tables sit in collapsible sections. Test and evaluation counts are written by `scripts/readme_counts.py` and checked by `just check`, never typed by hand.
