# 0083. Diagrams drawn by script, in the landing zone's image style

**Status:** Superseded by [0123](../0123-docs.md), 25 December 2026. Accepted 20 December 2026.

Partly supersedes [0072](0072-readme-and-diagrams.md) (diagrams).

## Context

Decision 0072 put the README diagrams in draw.io. The landing zone has since redrawn its images with Python scripts to one written style spec, drawn as built, and keeps only images in docs/images (landing-zones #219 and #225). This app was the first workload the landing zone vended, so its images should read as part of the same set.

## Decision

docs/images holds images only, with one-word names. Each image is drawn by a script in scripts/diagrams, with the official icons and Geist fonts beside it, then run through svg-for-github.py. Every image follows the Style section of scripts/diagrams/README.md, copied from the landing zone's spec: drawn as built, checked against the code, titled "AML agents: <topic>". AGENTS.md rule 29 points to it. Each .drawio file is deleted in the change that redraws its image. The overview comes first (#36).

## Rationale

A script redraws the same way every time, reviews as a diff, and keeps the two repos' images consistent.

## Implications

Supersedes the diagram part of decision 0072. architecture.svg becomes overview.svg and trust-boundaries.svg becomes trust.svg. All six images (overview, workflow, trust, identity, network, assurance) are drawn by script, and no .drawio files remain.
