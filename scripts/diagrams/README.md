# Diagrams

Every image in the repo lives in [`docs/images/`](../../docs/images/), and nothing else does. This folder holds what draws them. The Style section is copied from [landing-zones](https://github.com/euginevd/landing-zones/tree/main/scripts/diagrams), so the two repos read as one set; when a rule changes there, copy it here too.

To change a diagram that has a script, edit the script, run it, then make the SVG render on GitHub:

```sh
python3 scripts/diagrams/overview.py
scripts/diagrams/svg-for-github.py docs/images/overview.svg
```

GitHub serves SVGs opened on their own with a policy that blocks embedded images and fonts, so `svg-for-github.py` inlines each icon and adds system font fallbacks. It's safe to run more than once.

| Image | What it shows | Drawn by |
| --- | --- | --- |
| [overview.svg](../../docs/images/overview.svg) | Platform overview | [overview.py](overview.py) |
| [enterprise.svg](../../docs/images/enterprise.svg) | In the enterprise: both repos and pipelines, what the landing zone vends and what this repo builds, the AWS organisation and the enterprise services | [enterprise.py](enterprise.py) |
| [identity.svg](../../docs/images/identity.svg) | Identity and access: people, pipelines, agents and tool calls | [identity.py](identity.py) |
| [workflow.svg](../../docs/images/workflow.svg) | Alert workflow: the steps, agents, tools, analyst decision and records | [workflow.py](workflow.py) |
| [trust.svg](../../docs/images/trust.svg) | Trust boundaries and customer data | [trust.py](trust.py) |
| [network.svg](../../docs/images/network.svg) | Network: the workload VPC, private endpoints and the path to the bank | [network.py](network.py) |
| [assurance.svg](../../docs/images/assurance.svg) | Assurance: tests, evals, red teaming, release stages, monitoring, the audit trail and control mapping | [assurance.py](assurance.py) |
| [journey.svg](../../docs/images/journey.svg) | Journey: the project's eight phases, and where the made-up story is up to. It's the one image that marks what's done and what's later, as arch-desk's does | [journey.py](journey.py) |
| [icon-reef.svg](../../docs/images/icon-reef.svg), [icon-platform.svg](../../docs/images/icon-platform.svg), [icon-umbrella.svg](../../docs/images/icon-umbrella.svg) | Icons for the README's links to the group's other repos | Drawn by hand |
| [social.png](../../docs/images/social.png) | GitHub social preview | [social.py](social.py) |
| [case-system.png](../../docs/images/case-system.png) | The stub case system web app showing the `just demo` proof case (ALT-000080) | A screenshot, not drawn: the proof case run through `LocalSystem` in the `assisted` rollout stage, served by `aml_stubs.server`, 1440 × 700 at 2x, browser clock set to 11 Nov 2026 so the deadline reads in the future |

Every image is drawn by a script; no draw.io files remain (decision 0083).

GitHub doesn't read the social preview from the repo: after you redraw it, upload it by hand under Settings, Social preview. `social.py` needs the Playwright CLI.

## Style

Every image follows this spec, so the set reads as one piece of work. Check a new or changed image against it before it goes in. When a review teaches something that applies to every image, add it here as one rule, in the group it belongs to, and don't repeat it.

### What to draw

1. **As built.** Draw everything as if it's already built. No "target state", "planned", "proposed" or built-versus-not markers. Gaps between an image and the code go to GitHub issues, not onto the image.
2. **Checked.** Check every box against the repo, the specs and each vendor's own docs before it goes in.
3. **One job per image.** Point to the image that covers a topic ("→ network image") instead of repeating it.
4. **Once, not three times.** When the clouds share a structure or a fact, draw it once: as capability rows with the cloud logos in the header, or as one line under the cloud cards. Keep per-cloud columns only for what really differs.
5. **Even rows.** The same number of items per cloud, one-line labels, plain text lines rather than rows of small chips.
6. **Category first.** Lead with the category and show the tool as the example ("SIEM: Sentinel"). Put a small tool name beside any logo a reader may not know.
7. **Real paths.** Draw traffic only through the controls it really passes: public edge traffic goes to private origins, not through the central firewall, unless the design routes it there. Keep management and policy services (Network Manager, IPAM) off the traffic path.
8. **Approvals where they happen.** Show each approval at its step ("Prod approval, after change authorisation"; "Plan, approve and apply").
9. **Keep things apart that are apart.** New vending and brownfield onboarding are separate. Numbered deployment layers get solid teal folder tags, other folders outlined tags, so capability rows never read as a deployment order.
10. **Say what flows between layers** in one plain line ("tenants consume platform outputs without modifying the platform").

### Wording

1. Plain Australian English. Write "and", never "&".
2. Use each vendor's current, full product names in its own column: "Microsoft Foundry", "Microsoft Defender for AI Services", "Workload Identity Federation pool", "Application Load Balancer" (not "ALB" in Google Cloud). Azure and Entra ID log settings are "diagnostic settings".
3. Keep conditions and avoid absolutes: "where supported", "supported dedicated links", "approved WAF endpoints", "applicable" rather than "every" unless a check really runs on everything, "protected against unauthorised changes" rather than "can't be turned off". Deny controls "restrict", they don't "block".
4. Identity: AWS and Google Cloud sign-in is "Entra ID federation"; name both halves ("SAML federation, SCIM provisioning"). Privileged access is "through PIM, with independent emergency access", and standing access is "No standing admin, except emergency accounts". Emergency accounts are named as such ("Emergency Global Administrators"), with hardware security keys, "independent of federation and the primary vault". Azure's still live in Entra ID, so never "outside Entra".
5. Credentials: "no long-lived deployment credentials", not "no keys". Name how a tool authenticates ("Federated IAM role for Sentinel ingestion", "Pulls using workload identity federation").
6. Networks: "workload network", never "team network". Regions are "primary and recovery regions"; don't imply native region pairing or automatic failover.
7. Resilience: RTO, RPO and retention are bank-defined targets, never CPS 230 thresholds. A recovery point under a day comes from replication, not backups alone. Failover routes traffic to healthy recovery capacity; nothing is "moved". CPS 230 wording is "operational tolerance levels".
8. Compliance and data: control mappings say "Mapped to ..." and "Not certified". Post-quantum is "readiness", "where supported". Data residency says "Australian customer data" ("Singapore holds no Australian customer data").
9. Evidence integrity is a "Signed evidence manifest": SHA-256 hashes in a digitally signed manifest, not a "signed hash".

### Visual system

**Canvas and colour.** 1800px wide, height as the content needs. Off-white paper (#F6F7F5), white cards with a light rule (#DDE3E0), ink text (#111716), teal (#0B6B74) as the only accent, amber only for failure paths and alerts. No gradients, navy, background patterns, shadow layers, or legend keys for a single box style.

**Title.** "AML agents: <topic>" at 38px bold, top left, with a one-line subtitle under it. The legend sits top right, on the title line.

**Type.** Geist for text, Geist Mono for paths and small labels. Nothing under 14px. If text doesn't fit, cut words, wrap a pill onto two lines or widen the column; never shrink the type or cut agreed wording.

| Use | Size |
| --- | --- |
| Title | 38 |
| Section or lane name | 24 |
| Card heading, subtitle | 18 |
| Body | 16 |
| Sub-lines, chips, pills, arrow labels | 14 |

Service labels under icons use weight 600.

**Clouds.** Each cloud is a tinted column with its logo and name as the header: AWS #FFF6E8 / #EDC27E, Azure #EDF4FC / #A4C6EA, Google Cloud #EEF7F0 / #A9D6B6. Always AWS, Azure, Google Cloud, left to right.

**Lanes and steps.** Each row of a lane-based image starts with a lane card (#EEF5F5, rule #B9D6D8) holding the lane's icon or number, its name at 24px and a two or three line sub-line. Numbered teal circles with white numbers mark steps or sections, in reading order.

**Arrows.** 2.4px strokes, round caps and joins, bends rounded at radius 10, a 12px filled arrowhead in the line's colour. Use `line()` and `pth()` from [overview.py](overview.py). Arrows never cross: feed several columns from one shared bar with short straight arrows; where a crossing can't be avoided, the line hops over. Labels are Geist Mono 14px teal, beside the line, never on it.

| Line | Style | Means |
| --- | --- | --- |
| Solid teal (#0B6B74) | One head | Main flow, ingress, logs, authentication |
| Dashed teal, "7 5" | One head, or both for hybrid links | Alternate or emergency route, findings, hybrid links |
| Dotted teal, "1 5" at 3px | One head | Applies to, or policy checks |
| Solid slate (#3F4A47) | One head | Egress to the internet |
| Dotted slate, "1 5" at 3px | Both heads | Between clouds |

**Pills.** Teal pill with a shield for a control or approval gate; amber pill with a warning or bell for a failure path or alert.

**Icons.** Official vendor icons, teal outline icons where none exist. 26 to 28px in cards, 36 to 48px in headers.

**Footer.** No footer label. Only the repo link, `github.com/euginevd/aml-agents`, in Geist Mono 14px teal, bottom right.

**Social preview.** `docs/images/social.png`, 1280 × 640, drawn by [social.py](social.py) from one template shared with [landing-zones](https://github.com/euginevd/landing-zones/tree/main/scripts/diagrams); only its `CONTENT` block differs. Same paper, Geist and teal, no logo and no footer label. A short eyebrow, a two-line title, one plain line under it, a white card with three logos on the right, and the strip "Multi-cloud landing zones, provides foundations for, AML agents" with this repo's chip filled teal. The repo link sits bottom right. Keep everything inside GitHub's 80px safe border, and check the title still reads at phone thumbnail size (about 400px wide). Change the template in both repos together.

Icons in [icons/](icons/) come from the official AWS Architecture Icons (January 2026 set), plus each tool's own logo; fonts in [fonts/](fonts/) are Geist under the SIL Open Font Licence. AWS names and logos are trademarks of Amazon.com, Inc., used only to identify the platform and its services.
