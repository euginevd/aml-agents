# Diagrams

Every image in the repo lives in [`docs/images/`](../../docs/images/), and nothing else does. This folder holds what draws them, in the same style as [landing-zones](https://github.com/euginevd/landing-zones/tree/main/scripts/diagrams), so the two repos read as one set.

To change a diagram that has a script, edit the script, run it, then make the SVG render on GitHub:

```sh
python3 scripts/diagrams/overview.py
scripts/diagrams/svg-for-github.py docs/images/overview.svg
python3 scripts/diagrams/workflow.py
scripts/diagrams/svg-for-github.py docs/images/workflow.svg
```

GitHub serves SVGs opened on their own with a policy that blocks embedded images and fonts, so `svg-for-github.py` inlines each icon and adds system font fallbacks. It's safe to run more than once.

| Image | What it shows | Drawn by |
| --- | --- | --- |
| [overview.svg](../../docs/images/overview.svg) | Platform overview | [overview.py](overview.py) |
| [workflow.svg](../../docs/images/workflow.svg) | Alert workflow | [workflow.py](workflow.py) |
| [trust-boundaries.svg](../../docs/images/trust-boundaries.svg) | Trust boundaries | Hand-written SVG, until it's redrawn |

Each `.drawio` file is deleted in the change that redraws its image (decision 0083).

## Style

Every image follows one spec, so the set reads as one piece of work. Check a new or changed image against it before it goes in.

**As built.** Draw everything as if it's already built: a secure by design 2027 build for a bank. No "target state", "planned", "proposed" or built-versus-not markers on any image. Gaps between the images and the code go to GitHub issues, not onto the images.

**Canvas and colour.** 1800px wide, height as the content needs. Off-white paper (#F6F7F5), white cards with a light rule (#DDE3E0), ink text (#111716), teal (#0B6B74) as the only accent, amber only for failure paths and alerts. No gradients, no navy, no background pattern.

**Title.** "AML agents: <topic>" at 38px bold, top left, with a one-line subtitle under it. The legend sits top right, on the title line.

**Type scale.** Geist for text, Geist Mono for paths and small labels. Nothing under 14px.

| Use | Size |
| --- | --- |
| Title | 38 |
| Section or lane name | 24 |
| Card heading | 18 |
| Body | 16 |
| Subtitle | 18 |
| Sub-lines, chips, pills, arrow labels | 14 |

Keep text short. If a card overflows at these sizes, cut words, don't shrink the type. Write "and", never "&".

**AWS.** The AWS account is a tinted column with its logo and name as the header: #FFF6E8 fill, #EDC27E rule, the same as in landing-zones.

**Lanes.** Each row of a lane-based image starts with a lane card on the left: a tinted card (#EEF5F5, rule #B9D6D8) with the lane's icon or number, its name at 24px and a two or three line sub-line.

**Steps and sections.** Numbered teal circles (white number) mark steps or sections, in reading order.

**Arrows.** One system for every image: 2.4px strokes, round caps and joins, bends rounded at radius 10, and a 12px filled arrowhead in the line's colour. Use `line()` and `pth()` from [overview.py](overview.py).

| Line | Style | Means |
| --- | --- | --- |
| Solid teal (#0B6B74) | One head | Main flow, ingress, logs, authentication |
| Dashed teal, "7 5" | One head, or both for hybrid links | Alternate or emergency route, findings, hybrid links |
| Dotted teal, "1 5" at 3px | One head | Applies to, or policy checks |
| Solid slate (#3F4A47) | One head | Egress to the internet |

Arrow labels are Geist Mono 14px teal, beside the line, never on it.

**Pills.** Teal pill with a shield for a control or approval gate; amber pill with a warning or bell for a failure path or alert.

**Icons.** Official vendor icons, 26 to 28px in cards and 36 to 48px in headers. Outline icons are teal at the same sizes.

**Footer.** No footer label. Only the repo link, `github.com/euginevd/aml-agents`, in Geist Mono 14px teal, bottom right.

Icons in [icons/](icons/) come from the official AWS Architecture Icons (January 2026 set), plus each tool's own logo; fonts in [fonts/](fonts/) are Geist under the SIL Open Font Licence. AWS names and logos are trademarks of Amazon.com, Inc., used only to identify the platform and its services.
