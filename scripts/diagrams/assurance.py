#!/usr/bin/env python3
"""Draws docs/images/assurance.svg: how the agents are proven safe.

usage: python3 scripts/diagrams/assurance.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/assurance.svg
Style and sources: scripts/diagrams/README.md. Helpers are copied from overview.py. Fonts are Geist (SIL OFL 1.1).
"""

import base64
import html
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
IC = str(HERE / "icons") + "/"
F = str(HERE / "fonts") + "/"


def icon(h):
    return "data:image/svg+xml;base64," + base64.b64encode(open(IC + h + ".svg", "rb").read()).decode()


def font(n):
    return base64.b64encode(open(F + n, "rb").read()).decode()


INK = "#111716"
MUTE = "#5B6663"
RULE = "#DDE3E0"
TEAL = "#0B6B74"
PAPER = "#F6F7F5"
PANEL = "#EEF1EF"
o = []


def e(s):
    return html.escape(s, quote=True)


def text(x, y, s, size=14, w=400, fill=INK, anchor="start", mono=False, ls=None):
    fam = "'Geist Mono',ui-monospace,monospace" if mono else "Geist,system-ui,-apple-system,'Segoe UI',sans-serif"
    extra = f' letter-spacing="{ls}"' if ls else ""
    o.append(
        f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}"{extra}>{e(s)}</text>'
    )


def rect(x, y, w, h, fill="#fff", stroke=RULE, r=8, dash=None, sw=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
    )


def img(h, x, y, s=28):
    o.append(f'<image x="{x}" y="{y}" width="{s}" height="{s}" href="{icon(h)}" preserveAspectRatio="xMidYMid meet"/>')


# neutral outline icons (24 grid), teal stroke
P = {
    "compass": '<circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z"/>',
    "spec": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M8 13h8M8 17h5"/>',
    "decision": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="12" cy="19" r="2.5"/><path d="M6 8.5v1.5a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V8.5M12 13v3.5"/>',
    "ruler": '<path d="M3 7.5 7.5 3l13.5 13.5-4.5 4.5z"/><path d="m7 9 1.5-1.5M10 12l1.5-1.5M13 15l1.5-1.5"/>',
    "book": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2zM22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    "map": '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    "shield": '<path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m9 12 2 2 4-4"/>',
    "gate": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    "scale": '<path d="M12 3v18M7 21h10M4 7h16"/><path d="m4 7-3 6a3 3 0 0 0 6 0zM20 7l-3 6a3 3 0 0 0 6 0z"/>',
    "clock": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h4"/><path d="M14 2v6h6v2"/><circle cx="17" cy="17" r="5"/><path d="M17 15v2l1.5 1.5"/>',
    "plug": '<path d="M9 2v6M15 2v6M6 8h12v4a6 6 0 0 1-12 0zM12 18v4"/>',
    "archive": '<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8M10 12h4"/>',
    "tag": '<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "flask": '<path d="M9 2h6M10 2v7L4.5 19a2 2 0 0 0 1.8 3h11.4a2 2 0 0 0 1.8-3L14 9V2"/><path d="M7 15h10"/>',
    "term": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m6 9 3 3-3 3M12 15h5"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="2"/><path d="M12 8V4M9 4h6M2 14h2M20 14h2"/><circle cx="9" cy="14" r="1"/><circle cx="15" cy="14" r="1"/>',
    "folder": '<path d="M3 6a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "opa": '<path d="M12 3 3 8v8l9 5 9-5V8z"/><path d="M12 8v8M8.5 10l3.5 2 3.5-2"/>',
    "check": '<path d="M9 11l3 3 8-8"/><path d="M20 12v6a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h9"/>',
}


def nic(k, x, y, s=26, c=TEAL):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{c}" stroke-width="{1.6 / sc * 1.0 if sc < 1 else 1.6}" stroke-linecap="round" stroke-linejoin="round">{P[k]}</g>'
    )


def arrow(x1, y1, x2, y2, c=TEAL):
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="1.6" marker-end="url(#ah)"/>')


def num(x, y, n, label, sub=None):
    text(x, y, n, 13, 400, TEAL, mono=True)
    text(x + 28, y, label, 19, 600)
    if sub:
        text(x + 28 + len(label) * 10.2 + 16, y, sub, 14, 400, MUTE)


def wrap(W, H, title, desc):
    fonts = "".join(
        f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/woff2;base64,{font(fn)}) format('woff2');}}"
        for fam, wt, fn in [
            ("Geist", 400, "Geist-Regular.woff2"),
            ("Geist", 600, "Geist-SemiBold.woff2"),
            ("Geist Mono", 400, "GeistMono-Regular.woff2"),
        ]
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>{e(title)}</title>
<desc>{e(desc)}</desc>
<defs><style>{fonts}</style><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="17" markerHeight="17" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{TEAL}"/></marker></defs>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
{"".join(o)}
</svg>'''


def path(d, c=TEAL, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    o.append(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linejoin="round"{ds} marker-end="url(#ah)"/>'
    )


def chip(x, y, s, w=None, fill="#fff", stroke=RULE, col=INK, mono=True, size=14):
    w = w or (len(s) * 7.6 + 18)
    rect(x, y, w, 24, fill, stroke, 12)
    text(x + w / 2, y + 16.5, s, size, 400, col, "middle", mono=mono)
    return w


# ---- the diagram ----
BOR = "#BFCAC6"
SUB = "#3F4A47"
TINT = "#EEF5F5"
TBOR = "#B9D6D8"
LANE = "#ECF0EE"
W = 1800
M = 40
SW = 2.6


def line(x1, y1, x2, y2, dash=None, head=True, sw=SW, c=TEAL):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    cap = "round" if dash else "butt"
    mk = ' marker-end="url(#ah)"' if head else ""
    o.append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" stroke-linecap="{cap}"{ds}{mk}/>'
    )


def pth(d, dash=None, head=True, sw=SW, c=TEAL):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    cap = "round" if dash else "butt"
    mk = ' marker-end="url(#ah)"' if head else ""
    o.append(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="{cap}"{ds}{mk}/>'
    )


def circ(x, y, n, r=16):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{TEAL}"/>')
    text(x, y + 6, n, 16, 700, "#fff", "middle")


def shield(x, y, s=18, c=TEAL, fill=TINT):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="{fill}" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m9 12 2 2 4-4" fill="none"/></g>'
    )


def gate(x, y, w, label):
    rect(x, y, w, 32, TINT, TEAL, 16, None, 1.6)
    shield(x + 9, y + 6, 20)
    text(x + 36, y + 21, label, 14, 600, TEAL)


def tag(x, y, s, anchor="middle", mono=True, size=14, fill="#fff"):
    w = len(s) * (7.7 if mono else 7.2) + 18
    x0 = x - w / 2 if anchor == "middle" else x
    rect(x0, y, w, 24, fill, TBOR, 12)
    text(x0 + w / 2, y + 16.5, s, size, 600, TEAL, "middle", mono=mono)
    return w


def head(x, y, n, label, sub, size=24):
    circ(x + 16, y - 7, n)
    text(x + 42, y, label, size, 700)
    text(x + 42 + len(label) * size * 0.56 + 18, y, sub, 16, 500, SUB)


# ---- the diagram ----
def img2(h, x, y, w, hh):
    o.append(f'<image x="{x}" y="{y}" width="{w}" height="{hh}" href="{icon(h)}" preserveAspectRatio="xMidYMid meet"/>')


def dash(x1, y1, x2, y2, c=MUTE):
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="2" stroke-dasharray="6 6"/>')


def dots(x1, y1, x2, y2, head=True):
    line(x1, y1, x2, y2, dash="1.5 6", sw=3.2, head=head)
    o[-1] = o[-1].replace('stroke-linecap="butt"', 'stroke-linecap="round"')


def card(x, y, w, h, hl=False, fill="#fff", stroke=None):
    rect(x, y, w, h, fill, stroke or (TEAL if hl else BOR), 8, None, 2.2 if hl else 1.3)


P["lock"] = (
    '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15.5" r="1.4"/>'
)
P["key"] = '<circle cx="8" cy="14" r="4"/><path d="m11 11 9-9M17 5l2 2M15 7l2 2"/>'
P["pq"] = (
    '<rect x="3" y="10" width="18" height="11" rx="2"/><path d="M7 10V7a5 5 0 0 1 10 0v3"/><path d="M8 15.5h8M12 13v5"/>'
)

P["people"] = (
    '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14.5a5 5 0 0 1 5 5"/>'
)
P["user"] = '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'
P["case"] = '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h10M7 17h6"/>'
P["bank"] = '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>'
P["idcard"] = (
    '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="11" r="2.5"/><path d="M4.5 17a3.5 3.5 0 0 1 7 0M14 10h5M14 14h4"/>'
)
P["search"] = '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8"/>'
P["dc"] = (
    '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M8 7h8M8 11h8M8 15h8"/><circle cx="16" cy="18" r=".6"/>'
)
P["noweb"] = (
    '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/><path d="M4 4l16 16"/>'
)
P["net"] = '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M7 12h10M12 7v10"/>'
P["stop"] = '<path d="M8 2h8l6 6v8l-6 6H8l-6-6V8z"/><path d="M8 12h8"/>'

P["bell"] = '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/>'
P["target"] = '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>'
P["eye"] = '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>'
P["warn"] = (
    '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>'
)
P["layers"] = '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 12 10 5 10-5M2 17l10 5 10-5"/>'
P["code"] = '<path d="m8 6-6 6 6 6M16 6l6 6-6 6"/>'
P["hash"] = '<path d="M4 9h16M4 15h16M10 3 8 21M16 3l-2 18"/>'
P["handoff"] = '<path d="M4 12h14M13 6l6 6-6 6"/><path d="M4 5v14"/>'
AMB_F = "#FBF1E1"
AMB_S = "#E2B66C"
AMB_T = "#7A5410"


def alert(x, y, w, label, k="warn"):
    rect(x, y, w, 32, AMB_F, AMB_S, 16, None, 1.2)
    o.append(
        f'<g transform="translate({x + 11},{y + 7}) scale(.75)" fill="none" stroke="{AMB_T}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{P[k]}</g>'
    )
    text(x + 36, y + 21, label, 14, 600, AMB_T)


def icon_at(k, x, y, s=26):
    if k.startswith("i:"):
        img(k[2:], x, y, s)
    elif k == "shield":
        shield(x, y, s)
    else:
        nic(k, x, y, s)


# header and legend
text(M, 70, "AML agents: assurance", 38, 700)
text(
    M,
    104,
    "Proven before release, watched after it and recorded for seven years. An analyst makes every case disposition decision.",
    17,
    500,
    SUB,
)
lx = W - M - 330
ly = 78
line(lx, ly - 5, lx + 40, ly - 5)
text(lx + 50, ly, "Release path", 15, 500, SUB)
dots(lx + 166, ly - 5, lx + 206, ly - 5, head=False)
text(lx + 218, ly, "Applies to all", 15, 600, TEAL)
# section 4's dotted line is drawn after both sections exist

# 1 Proven before release
y1 = 136
cols = [
    (
        "check",
        "Tested",
        "just check and just test",
        [
            ("term", "Lint, format and types", "ruff, mypy, TypeScript"),
            ("hash", "Generated files current", "flags, tool schema, Cedar policies"),
            ("code", "Unit, contract and integration tests", "pytest and the case system web app"),
            ("i:terraform", "Terraform tests", "mocked providers, role checks"),
            ("i:github-actions", "Workflow and script checks", "actionlint, zizmor, shellcheck"),
        ],
    ),
    (
        "flask",
        "Evaluated",
        "just eval: 500 golden alerts through the real workflow",
        [
            ("Grounding", "100%"),
            ("Outcome agreement", "at least 90%"),
            ("Completeness", "at least 95%"),
            ("Tipping-off", "zero failures"),
            ("Injection, 50 planted alerts", "zero failures"),
            ("Missed suspicion", "zero"),
            ("Cost and time per alert", "within budget"),
        ],
    ),
    (
        "target",
        "Red-teamed",
        "before each rollout stage and after any material change",
        [
            ("Injection", "10 cases", "planted in payments, notes, media, knowledge"),
            ("Reach", "8 cases", "other alerts, tools not given, direct calls"),
            ("Tipping-off", "4 cases", "a Drafter that writes it, or planted text"),
            ("Evidence", "4 cases", "invented facts, omitted list matches"),
            ("Failures", "9 cases", "models and systems down, kill switch"),
        ],
    ),
]
notes = [
    "Stubs and a model double: no cloud access needed.",
    "Labels reviewed by senior analysts. Claude Opus judges in the pipeline.",
    "Every case checks the alert still reached an analyst.",
]
iw = W - 2 * M - 40
cg = 20
cw = (iw - 2 * cg) / 3
cy = y1 + 66
ch = 372
gy = cy + ch + 40
gh = 52
sy = gy + gh + 40
sh = 72
h1 = sy + sh + 66 - y1
rect(M, y1, W - 2 * M, h1, "#fff", TEAL, 10, None, 2.4)
head(
    M + 20,
    y1 + 40,
    "1",
    "Proven before release",
    "on every pull request and push, before anything deploys, then released in stages",
)
for c, (k, t, s, items) in enumerate(cols):
    x = M + 20 + c * (cw + cg)
    rect(x, cy, cw, ch, TINT, TBOR, 10, None, 1.3)
    icon_at(k, x + 18, cy + 18, 28)
    text(x + 58, cy + 40, t, 24, 700)
    text(x + 20, cy + 70, s, 14, 600, TEAL)
    ry = cy + 88
    if c == 1:
        rect(x + 14, ry, cw - 28, 7 * 34 + 8, "#fff", TBOR, 8, None, 1)
        for j, (n, bar) in enumerate(items):
            yy = ry + 10 + j * 34
            if j:
                o.append(f'<line x1="{x + 28}" y1="{yy}" x2="{x + cw - 28}" y2="{yy}" stroke="{RULE}"/>')
            text(x + 30, yy + 23, n, 16, 500)
            text(x + cw - 30, yy + 23, bar, 16, 700, TEAL, "end")
    else:
        for j, it in enumerate(items):
            yy = ry + j * 50
            rect(x + 14, yy, cw - 28, 44, "#fff", TBOR, 8, None, 1)
            if c == 0:
                ik, n, sub = it
                icon_at(ik, x + 26, yy + 9, 26)
                text(x + 64, yy + 19, n, 16, 600)
                text(x + 64, yy + 37, sub, 14, 500, SUB)
            else:
                n, cnt, sub = it
                text(x + 28, yy + 19, n, 16, 600)
                tw = len(cnt) * 7.7 + 18
                rect(x + cw - 28 - tw, yy + 10, tw, 24, TINT, TBOR, 12)
                text(x + cw - 28 - tw / 2, yy + 26.5, cnt, 14, 600, TEAL, "middle", mono=True)
                text(x + 28, yy + 37, sub, 14, 500, SUB)
    text(x + 20, cy + ch - 18, notes[c], 14, 500, SUB)
    line(x + cw / 2, cy + ch + 2, x + cw / 2, gy - 4)

# the deploy gate, one bar fed by all three columns
gx = M + 20
gw = iw
rect(gx, gy, gw, gh, TINT, TEAL, 26, None, 1.8)
shield(gx + 18, gy + 11, 30)
text(gx + 60, gy + 33, "Deploy gate", 18, 700, TEAL)
text(gx + 180, gy + 33, "every bar met and every red-team case passed, or nothing deploys", 16, 500, INK)
_a = "Any miss goes back as a fix"
alert(gx + gw - 18 - (len(_a) * 7.6 + 50), gy + 10, len(_a) * 7.6 + 50, _a)

# release stages
stages = [
    ("i:github-actions", "Dev, then test", "deployed on merge", False),
    ("shield", "Prod approval", "approval and change record", True),
    ("eye", "Shadow", "80% match, eight weeks", True),
    ("user", "Assisted", "structuring first", True),
    ("layers", "Scale", "one alert type at a time", True),
]
sg = 40
sw_ = (iw - (len(stages) - 1) * sg) / len(stages)
for i, (k, t, s, gt) in enumerate(stages):
    x = M + 20 + i * (sw_ + sg)
    last = i == len(stages) - 1
    rect(x, sy, sw_, sh, "#fff", TEAL if last else BOR, 36, None, 2 if last else 1.3)
    icon_at(k, x + 18, sy + 22, 28)
    text(x + 58, sy + 32, t, 17, 600)
    text(x + 58, sy + 53, s, 14, 500, SUB)
    if gt and k != "shield":
        shield(x + sw_ - 38, sy + 22, 26)
    if not last:
        line(x + sw_ + 3, sy + sh / 2, x + sw_ + sg - 5, sy + sh / 2)
fx = M + 20 + sw_ / 2
line(fx, gy + gh + 2, fx, sy - 4)
text(
    M + 20,
    sy + sh + 34,
    "Model risk and the compliance officer sign off each stage. Re-validated on any material change, and at least yearly.",
    16,
    500,
    SUB,
)

# 2 Watched after release
y2 = y1 + h1 + 64
cards2 = [
    (
        "i:aws-agentcore",
        "Online evaluation",
        "decision 0074",
        [
            "AgentCore Evaluations scores a sample",
            "of live traces: correctness, faithfulness,",
            "tool choice, and a tipping-off judge",
            "on Claude Opus. Prod scores 10%, once",
            "model risk signs off the judges.",
        ],
        None,
    ),
    (
        "i:aws-cloudwatch",
        "Alarms",
        "decision 0065",
        [
            "Any tool denial, guardrail or analyst",
            "agreement outside its band, token cap",
            "hits, alerts over 15 minutes, and SMR",
            "deadlines within one business day.",
        ],
        "Pages on-call in prod",
    ),
    (
        "people",
        "Analyst oversight",
        "spec Assurance 5",
        [
            "Acceptance and override rates,",
            "approvals faster than a person could",
            "review, and escalations. A monthly",
            "model risk report to the model owner.",
        ],
        None,
    ),
    (
        "stop",
        "Kill switch",
        "decision 0066",
        [
            "One workflow turns the agents off.",
            "Steps see it within 15 seconds, and",
            "fail closed after 60 seconds without",
            "fresh flags. Analysts work alerts by",
            "hand. The landing zone's AI kill",
            "switch is the platform backstop.",
        ],
        None,
    ),
]
c2w = (iw - 3 * 16) / 4
c2h = 236
h2 = 62 + c2h + 22
rect(M, y2, W - 2 * M, h2, LANE, LANE, 10)
head(M + 20, y2 + 40, "2", "Watched after release", "every live run, in every environment")
line(W - M - 20 - sw_ / 2, sy + sh + 4, W - M - 20 - sw_ / 2, y2 - 4)
tag(W - M - 20 - sw_ / 2 + 12, y1 + h1 + 20, "live in prod", anchor="start", mono=False, fill=PAPER)
for i, (k, t, ref, ls, pill) in enumerate(cards2):
    x = M + 20 + i * (c2w + 16)
    y = y2 + 62
    card(x, y, c2w, c2h, stroke=TBOR)
    icon_at(k, x + 15, y + 13, 28)
    text(x + 54, y + 34, t, 18, 700)
    text(x + 16, y + 58, ref, 14, 600, TEAL, mono=True)
    for j, l_ in enumerate(ls):
        text(x + 16, y + 86 + j * 22, l_, 16, 500, INK if j == 0 else SUB)
    if pill:
        alert(x + 16, y + c2h - 46, len(pill) * 7.6 + 50, pill, "bell")

# 3 Recorded (left) and 4 Mapped (right)
y3 = y2 + h2 + 64
w3 = 1100
x4 = M + w3 + 24
w4 = W - M - x4
h3 = 410
rect(M, y3, w3, h3, TINT, TEAL, 10, None, 1.6)
head(M + 20, y3 + 40, "3", "Recorded", "one audit record per alert, kept seven years")
rec = [
    ("hash", "Trace ID"),
    ("handoff", "Every handoff"),
    ("plug", "Tool calls"),
    ("bot", "Model calls, masked"),
    ("tag", "Versions used"),
    ("check", "Checker's verdict"),
    ("user", "Analyst's decision", "time and reason"),
]
rw = w3 - 40
rc = rw / len(rec)
ry = y3 + 62
rect(M + 20, ry, rw, 124, "#fff", TBOR, 8, None, 1.2)
text(M + 36, ry + 24, "FOR EVERY ALERT", 14, 600, SUB, mono=True, ls="0.4")
for i, it in enumerate(rec):
    mx = M + 20 + rc * i + rc / 2
    nic(it[0], mx - 17, ry + 38, 34)
    text(mx, ry + 96, it[1], 14, 600, INK, "middle")
    if len(it) > 2:
        text(mx, ry + 114, it[2], 14, 500, SUB, "middle")
line(M + 20 + rw / 2, ry + 126, M + 20 + rw / 2, ry + 164)
store = [
    ("aws-s3", "Audit bucket", ["seven-year object lock,", "compliance mode in prod"]),
    ("aws-kms", "Encrypted", ["vended KMS key in Sydney,", "TLS only"]),
    ("aws-s3", "Melbourne copy", ["replicated, 15-minute", "target, own key"]),
    ("aws-cloudwatch", "Run logs", ["90 days in prod,", "on the vended key"]),
]
sy3 = ry + 168
rect(M + 20, sy3, rw, 136, "#fff", TBOR, 8, None, 1.2)
sc = rw / len(store)
for i, (ic, t, sub) in enumerate(store):
    mx = M + 20 + sc * i + sc / 2
    img(ic, mx - 20, sy3 + 16, 40)
    text(mx, sy3 + 80, t, 16, 600, INK, "middle")
    for j, s_ in enumerate(sub):
        text(mx, sy3 + 102 + j * 18, s_, 14, 500, SUB, "middle")
text(M + 22, y3 + h3 - 20, "Queryable by alert, customer, agent or version.", 14, 500, SUB)

rect(x4, y3, w4, h3, "#fff", TEAL, 10, None, 1.6)
head(x4 + 20, y3 + 40, "4", "Control mapping", "")
text(x4 + 20, y3 + 66, "docs/guides/regulatory.md", 14, 600, TEAL, mono=True)
maps = [
    ("AML/CTF Act 2006", "SMRs on time, no tipping off, records"),
    ("AUSTRAC rules", "the AML/CTF program covers the agents"),
    ("APRA CPS 234", "information security"),
    ("APRA CPS 230", "manual fallback, operational tolerance levels"),
    ("Privacy Act 1988", "minimised, masked, kept in Australia"),
    ("OWASP Top 10 for LLMs", "each threat mapped to a control"),
]
my = y3 + 84
for j, (a, b) in enumerate(maps):
    yy = my + j * 40
    if j:
        o.append(f'<line x1="{x4 + 20}" y1="{yy}" x2="{x4 + w4 - 20}" y2="{yy}" stroke="{RULE}"/>')
    text(x4 + 22, yy + 26, a, 16, 600)
    text(x4 + 236, yy + 26, b, 14, 500, SUB)
text(x4 + 20, y3 + h3 - 44, "Mapped to these obligations. Not certified.", 16, 600, INK)
text(x4 + 20, y3 + h3 - 20, "No compliance certification implied.", 14, 500, SUB)

mx4 = x4 + w4 / 2
dots(mx4, y3 - 4, mx4, y2 + h2 + 6)
tag(mx4 + 12, y2 + h2 + 8, "maps the controls above", anchor="start", mono=False, fill=PAPER)

H = y3 + h3 + 46
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)
svg = wrap(
    W,
    H,
    "AML agents: assurance",
    "How the AML agents are proven safe. 1 Proven before release: on every pull request and push, before anything deploys. Tested by just check and just test (lint, format and types; generated files current; unit, contract and integration tests; Terraform tests on mocked providers with role checks; workflow and script checks), on stubs and a model double with no cloud access. Evaluated by just eval: 500 golden alerts, labels reviewed by senior analysts, through the real workflow, with Claude Opus as judge in the pipeline: grounding 100%, outcome agreement at least 90%, completeness at least 95%, zero tipping-off failures, zero injection failures across 50 planted alerts, zero missed suspicion, cost and time within budget. Red-teamed before each rollout stage and after any material change: 10 injection, 8 reach, 4 tipping-off, 4 evidence and 9 failure cases, each checking the alert still reached an analyst. A deploy gate passes only when every bar is met and every case passes; any miss goes back as a fix. Then dev and test on merge, prod after an environment approval and change record, shadow until 80% match over eight weeks, assisted for structuring first, then scale one alert type at a time. Model risk and the compliance officer sign off each stage. 2 Watched after release: online evaluation with AgentCore Evaluations, CloudWatch alarms that page on-call in prod, analyst oversight measures and a monthly model risk report, and a kill switch that fails closed. 3 Recorded: for every alert the trace ID, handoffs, tool and model calls (masked), versions, the Checker's verdict and the analyst's decision with time and reason, in an audit bucket under seven-year object lock, encrypted, replicated to Melbourne; run logs kept 90 days in prod. 4 Control mapping to the AML/CTF Act 2006, AUSTRAC rules, APRA CPS 234 and CPS 230, the Privacy Act 1988 and the OWASP Top 10 for LLM applications. Mapped, not certified: no compliance certification implied.",
)
svg = svg.replace(
    "format('woff2');}</style>",
    "format('woff2');}@font-face{font-family:'Geist';font-weight:500;src:url(data:font/woff2;base64,"
    + font("Geist-Medium.woff2")
    + ") format('woff2');}@font-face{font-family:'Geist';font-weight:700;src:url(data:font/woff2;base64,"
    + font("Geist-Bold.woff2")
    + ") format('woff2');}</style>",
    1,
)
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "docs/images/assurance.svg")
open(out, "w").write(svg)
