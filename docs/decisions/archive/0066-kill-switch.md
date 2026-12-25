# 0066. Kill switch

**Status:** Superseded by [0117](../0117-flags.md), 25 December 2026. Accepted 19 December 2026.

## Context

The spec says what the switch does but not how it's flipped when a pull request and deploy would take too long.

## Decision

The app's kill switch is a manual GitHub workflow (kill-switch) that runs flags/kill_switch.py with the environment's deploy role: it deploys the live AppConfig flags with only `agents_enabled` changed, all at once. The steps read flags fresh, so runs in flight go to the manual path at their next step. A pull request to flags/definitions.yaml follows, so the next deploy keeps it off. The landing zone's AI kill switch stays the platform-level backstop.

## Rationale

Closest to Operations 3 and 6: the kill switch is the first move for severity 1, through the pipeline's own role rather than a person's.

## Implications

Changing only one flag in the live document means the switch can't undo another flag change by accident. The workflow needs the environment's vended variables, so like everything else here it does nothing until the landing zone sets them.
