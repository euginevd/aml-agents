# 0072. README and diagrams on the landing zone's current layout

**Status:** Superseded by [0123](../0123-docs.md), 25 December 2026. Accepted 20 December 2026.

Partly supersedes [0070](0070-hand-over.md) (the README). Partly superseded by [0083](0083-diagrams-by-script.md) (diagrams).

## Context

Decision 0070 laid the README out like the landing zone's at the time, with a Mermaid diagram. The landing zone has since moved to a Start here table, a Quick start, draw.io diagrams in one design system, an Engineering assurance section, a Status table, a docs table and a footer, and dropped its Licence section (landing-zones #130 to #185).

## Decision

The README follows the landing zone's current layout. How it works and What it builds are draw.io diagrams in docs/images, in the landing zone's design system and with official AWS icons, exported to SVG and run through its svg-for-github script.

## Rationale

The two repos are read together, so they should look and read the same way.

## Implications

Supersedes the README part of decision 0070. The Mermaid diagram is gone; the steps under it carry the same detail in text. The licence stays in LICENSE.
