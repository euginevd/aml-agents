---
type: runbook
owner: product owner (financial crime technology)
status: current
last-reviewed: 2026-12-19
---

# Kill switch

## When to use

The agents must stop in one environment: a severity 1 or 2 incident (spec Operations 3), suspected tipping off, a
data leak, or an injection that changed an output. Analysts keep working alerts by hand.

## Who runs it

The on-call engineer, on the incident lead's word. No approval is needed to switch off; switching back on needs the
incident lead and the model owner.

## Steps

1. In GitHub, run the **kill-switch** workflow (Actions, kill-switch, Run workflow) with the environment, state
   `off` and the incident number as the reason. It deploys the live AppConfig flags with only `agents_enabled`
   changed, all at once (`flags/kill_switch.py`).
2. Raise a pull request adding `env: {<env>: false}` to `agents_enabled` in `flags/definitions.yaml` and run
   `just generate`, so the next deploy doesn't switch the agents back on. Merge it as an emergency change.
3. If the app's switch isn't enough (for example an agent is calling models directly), ask the platform team for
   the landing zone's AI kill switch, which blocks every model and agent call for the account
   (landing-zones `docs/runbooks/ai-kill-switch.md`).
4. Tell the analysts' team leader that alerts are coming to them without drafts.

What happens to runs already going (decision 0081):

- Every step reads the switch, including Package, so a run's agents' work is withheld if the switch flips any time
  before its package is saved. A model call already under way finishes, but nothing it produces reaches the analyst.
- Packages already with analysts stay there. If the incident is about bad drafts, tell the analysts' team leader
  which alerts to work by hand (the dashboard's `package_saved` lines name them).
- The steps see the change within about 15 seconds. If AppConfig itself is down, they keep the last flags for up
  to 60 seconds, then treat the agents as switched off.

## How to confirm it worked

- The run's next step sends it to the manual path: new packages in the case system show "work this alert by hand".
- On the dashboard, AlertsNotReady rises and AlertsReady drops to zero.
- The AppConfig console (application `amla-<env>`, profile `flags`) shows the kill switch's deployment as
  complete, with `agents_enabled` off.

## How to undo it

Run the kill-switch workflow with state `on`, then revert the flags pull request. Only after the cause is fixed and
`just eval` covers it.

## Who to tell

The incident lead, the product owner, the compliance officer (always, for severity 1), and the analysts' team
leader. For a suspected leak, security too: APRA CPS 234 notice may be due within 72 hours.
