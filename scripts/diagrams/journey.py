#!/usr/bin/env python3
"""Draws docs/images/journey.svg, the eight phases of the made-up project and where it's up to.

usage: python3 scripts/diagrams/journey.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/journey.svg
Style: scripts/diagrams/README.md. The layout follows arch-desk's journey picture, so the two read as a pair.
"""

import html
import pathlib
import sys

INK = "#111716"
MUTE = "#46524F"
TEAL = "#0B6B74"
TINT = "#DDEBEA"
GREY = "#8FA09C"
PAPER = "#F6F7F5"

PHASES = [
    ("1. Initiate", "A request", "Sponsor", "done"),
    ("2. Business case", "Signed needs, a budget", "Review board, committee", "done"),
    ("3. Mobilise", "A plan and a team", "Finance, sponsor", "done"),
    ("4. Design", "A signed design pack", "Model risk, review board", "done"),
    ("5. Build and test", "A tested system", "Sponsor", "now"),
    ("6. Transition", "Live, first in shadow", "Boards, compliance", "later"),
    ("7. Operate", "Yearly reviews", "System’s owner", "later"),
    ("8. Retire", "Proof it’s gone", "Owner, change board", "later"),
]
BOX = {
    "done": f'fill="{TINT}" stroke="{TEAL}" stroke-width="2.4"',
    "now": f'fill="#FFFFFF" stroke="{TEAL}" stroke-width="6"',
    "later": f'fill="#FFFFFF" stroke="{GREY}" stroke-width="2.4" stroke-dasharray="10 8"',
}
W, H = 1800, 760
X0, BW, STEP, BH = 56, 388, 434, 176
o = []


def text(x, y, s, size, w=400, fill=INK, anchor="start", fam="Geist"):
    o.append(
        f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{fill}" '
        f'text-anchor="{anchor}">{html.escape(s)}</text>'
    )


def arrow(d):
    o.append(f'<path d="{d}" fill="none" stroke="{TEAL}" stroke-width="3" marker-end="url(#a)"/>')


text(56, 88, "AML agents: eight phases, and where it’s up to", 48, 700)
text(56, 140, "Each box shows what comes out, and who says yes", 30, fill=MUTE)
for i, (name, out, who, state) in enumerate(PHASES):
    x, y = X0 + STEP * (i % 4), 188 if i < 4 else 452
    o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="20" {BOX[state]}/>')
    cx = x + BW / 2
    text(cx, y + 58, name, 34, 600, anchor="middle")
    text(cx, y + 102, out, 26, anchor="middle")
    text(cx, y + 140, who, 26, fill=MUTE, anchor="middle")
    if i % 4 != 3:
        arrow(f"M{x + BW} {y + BH / 2}H{x + STEP - 2}")
arrow("M1552 364V398Q1552 408 1542 408H260Q250 408 250 418V449")
for x, state, label in [(56, "done", "Done"), (220, "now", "Under way"), (444, "later", "Later")]:
    o.append(f'<rect x="{x}" y="676" width="32" height="32" rx="8" {BOX[state].replace("10 8", "8 6")}/>')
    text(x + 48, 702, label, 26, fill=MUTE)
text(1746, 700, "github.com/euginevd/aml-agents", 22, fill=TEAL, anchor="end", fam="'Geist Mono'")

DESC = (
    "Initiate, Business case, Mobilise and Design are done. Build and test is under way. Transition, Operate and "
    "Retire come later. Each box shows what comes out, and who says yes."
)
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    'aria-labelledby="t d">\n<title id="t">AML agents: eight phases, and where it’s up to</title>'
    f'<desc id="d">{DESC}</desc>\n<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
    f'markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{TEAL}"/></marker></defs>\n'
    f'<rect width="{W}" height="{H}" fill="{PAPER}"/>\n' + "\n".join(o) + "\n</svg>\n"
)
out = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parents[2] / "docs/images/journey.svg")
pathlib.Path(out).write_text(svg, encoding="utf-8")
