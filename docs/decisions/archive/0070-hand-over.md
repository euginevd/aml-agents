# 0070. Hand-over and the local demo

**Status:** Withdrawn 25 December 2026: the hand-over is finished. Accepted 19 December 2026.

Partly superseded by [0072](0072-readme-and-diagrams.md) (the README).

## Context

The spec lists the README's sections but not a way to watch one alert go through without reading tests, and Test it needs one command that shows the app working.

## Decision

The README follows the landing-zones layout in Overview 7.1: centred title, pitch, badges, quick links, the note that the bank is fictional, then Why, How it works (a Mermaid diagram of the workflow), What it builds, Layout, Test it, Guides and Licence. docs/guides/production.md is the path to a live bank, mirroring the landing zone's production guide. `just demo` (`aml-demo`, in stubs/) runs one synthetic alert through the real workflow, agents and tools on the model double and prints what the analyst would see.

## Rationale

Closest to Overview 7 and 7.1, and to the landing zone's own README and production guide.

## Implications

The demo lives in stubs/ because it runs on the stubs and the model double, which AGENTS.md keeps out of app/. The README's test and eval counts are written by hand and need updating when they change. Phase 9's exit test, an independent review, is for a reviewer other than the builder.
