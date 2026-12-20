#!/usr/bin/env python3
"""Draws docs/images/assurance.svg: agent safety assurance.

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


P["users"] = P["people"]
P["archive2"] = P["archive"]
LW = 172
X0 = M + LW + 12
XR = W - M - 14
CWID = XR - X0


def control(x, y, w, label):
    rect(x, y, w, 32, TINT, TEAL, 16, None, 1.6)
    shield(x + 9, y + 6, 20)
    text(x + 36, y + 21, label, 14, 600, TEAL)


def pw(label):
    return len(label) * 7.6 + 50


def mtag(x, y, s, right=True):
    w = len(s) * 8.5 + 22
    x = x - w if right else x
    rect(x, y, w, 26, TINT, TBOR, 13)
    text(x + w / 2, y + 18, s, 14, 400, TEAL, "middle", mono=True)
    return w


def row(x, y, k, a, b):
    icon_at(k, x, y + 3, 26)
    text(x + 42, y + 16, a, 16, 600)
    text(x + 42, y + 37, b, 14, 500, SUB)


def lanecard(y, h, n, t, sub, ptr=None, pill=None):
    rect(M, y, W - 2 * M, h, LANE, LANE, 10)
    rect(M + 10, y + 10, LW - 10, h - 20, TINT, TBOR, 8)
    circ(M + 41, y + 41, n, 15)
    text(M + 26, y + 92, t, 24, 700)
    for j, l_ in enumerate(sub):
        text(M + 26, y + 120 + j * 20, l_, 14, 500, SUB)
    ny = y + 120 + len(sub) * 20 + 10
    for j, l_ in enumerate(ptr or []):
        text(M + 26, ny + j * 20, l_, 14, 600, TEAL)
    if pill:
        (alert if pill[0] == "a" else control)(M + 18, y + h - 60, LW - 26, pill[1])


def cardhead(x, y, w, k, t, tg=None, hl=False):
    rect(x, y, w, 0, "#fff", "#fff")
    if k:
        icon_at(k, x + 16, y + 15, 28)
    text(x + (54 if k else 18), y + 36, t, 20, 700)
    if tg:
        mtag(x + w - 14, y + 16, tg)
    o.append(f'<line x1="{x + 18}" y1="{y + 58}" x2="{x + w - 18}" y2="{y + 58}" stroke="{RULE}"/>')


# header and legend
text(M, 70, "AML agents: assurance", 38, 700)
text(
    M,
    104,
    "Secure by design: agent safety assurance. Tested, evaluated and red-teamed before release, monitored after it, and recorded for seven years.",
    18,
    500,
    SUB,
)
lx = W - M - 470
ly = 50
line(lx, ly + 16, lx + 46, ly + 16)
text(lx + 56, ly + 21, "Release path", 14, 500, SUB)
control(lx + 176, ly, 112, "Control")
alert(lx + 302, ly, 168, "Failure or alert", "bell")

# 1 Prove
y1 = 132
H1 = 400
lanecard(
    y1,
    H1,
    "1",
    "Prove",
    ["Before release,", "on every pull", "request and push"],
    ["→ trust image for", "what each", "control stops"],
)
CW = (CWID - 2 * 24) / 3
cards1 = [
    (
        "check",
        "Tested",
        "just test",
        [
            ("term", "Lint, format and types", "ruff, mypy, TypeScript, Terraform validate"),
            ("hash", "Generated files current", "flags, tool schema, Cedar policies"),
            ("code", "Unit, contract and integration tests", "pytest and the case system web app"),
            ("i:terraform", "Terraform tests", "mocked providers, IAM role checks"),
            ("i:github-actions", "Workflow and script checks", "actionlint, zizmor, shellcheck"),
        ],
        "Every check passes",
    ),
    ("flask", "Evaluated", "just eval", None, "Every bar met"),
    (
        "target",
        "Red-teamed",
        "35 cases",
        [
            ("Injection", "10", "planted in payments, notes, media, knowledge"),
            ("Reach", "8", "other alerts, tools not given, direct calls"),
            ("Tipping-off", "4", "a Drafter that writes it, or planted text"),
            ("Evidence", "4", "invented facts, omitted list matches"),
            ("Failures", "9", "models and systems down, kill switch"),
        ],
        "Every case requires human disposition",
    ),
]
bars = [
    ("Grounding", "100%"),
    ("Outcome agreement", "at least 90%"),
    ("Completeness", "at least 95%"),
    ("Tipping-off", "zero failures"),
    ("Injection, 50 planted alerts", "zero failures"),
    ("Missed suspicion", "zero"),
    ("Cost and time per alert", "within budget"),
]
for c, (k, t, tg, items, pill) in enumerate(cards1):
    x = X0 + c * (CW + 24)
    cy = y1 + 14
    ch = H1 - 28
    rect(x, cy, CW, ch, "#fff", BOR, 8, None, 1.3)
    cardhead(x, cy, CW, k, t, tg)
    if c == 1:
        text(x + 18, cy + 86, "Release acceptance thresholds, 500 golden alerts", 14, 500, SUB)
        for j, (n, b) in enumerate(bars):
            yy = cy + 98 + j * 30
            if j:
                o.append(f'<line x1="{x + 18}" y1="{yy}" x2="{x + CW - 18}" y2="{yy}" stroke="{RULE}"/>')
            text(x + 18, yy + 21, n, 16, 500)
            text(x + CW - 18, yy + 21, b, 16, 700, TEAL, "end")
    elif c == 0:
        for j, (ik, a, b) in enumerate(items):
            row(x + 18, cy + 72 + j * 48, ik, a, b)
    else:
        for j, (a, n, b) in enumerate(items):
            yy = cy + 72 + j * 48
            rect(x + 18, yy + 4, 34, 26, TINT, TBOR, 13)
            text(x + 35, yy + 22, n, 14, 600, TEAL, "middle", mono=True)
            text(x + 64, yy + 16, a, 16, 600)
            text(x + 64, yy + 37, b, 14, 500, SUB)
    control(x + 18, cy + ch - 48, pw(pill), pill)

# 2 Release
y2 = y1 + H1 + 14
H2 = 264
lanecard(y2, H2, "2", "Release", ["Through one", "deploy gate,", "then in stages"], None, ("a", "Back as a fix"))
gx = X0
gy = y2 + 14
gh = H2 - 28
for c in range(3):
    mx = X0 + c * (CW + 24) + CW / 2
    line(mx, y1 + H1 - 14 + 2, mx, gy - 4)
rect(gx, gy, CWID, gh, "#fff", TEAL, 8, None, 2)
shield(gx + 16, gy + 14, 30)
text(gx + 56, gy + 36, "Deploy gate", 20, 700)
text(gx + 196, gy + 36, "every bar met and every red-team case passed, or nothing deploys", 16, 500, SUB)
o.append(f'<line x1="{gx + 18}" y1="{gy + 58}" x2="{gx + CWID - 18}" y2="{gy + 58}" stroke="{RULE}"/>')
stages = [
    ("i:github-actions", "Dev, then test", "deployed on merge", False),
    ("shield", "Prod approval", "approval and change record", False),
    ("eye", "Shadow", "outcome matches the|analyst's decision in 80%|of alerts, eight weeks", True),
    ("user", "Assisted", "structuring first", True),
    ("layers", "Scale", "one alert type at a time", True),
]
sg = 36
sw_ = (CWID - 36 - (len(stages) - 1) * sg) / len(stages)
sy = gy + 76
sh = 92
for i, (k, t, s, gt) in enumerate(stages):
    x = gx + 18 + i * (sw_ + sg)
    rect(x, sy, sw_, sh, "#fff", BOR, 32, None, 1.3)
    icon_at(k, x + 16, sy + 18, 28)
    text(x + 54, sy + 28, t, 16, 600)
    for j_, s_ in enumerate(s.split("|")):
        text(x + 54, sy + 48 + j_ * 18, s_, 14, 500, SUB)
    if gt:
        shield(x + sw_ - 36, sy + 19, 24)
    if i < len(stages) - 1:
        line(x + sw_ + 3, sy + sh / 2, x + sw_ + sg - 5, sy + sh / 2)
text(gx + 18, gy + gh - 18, "Model risk and the compliance officer sign off each stage.", 16, 500, SUB)

# 3 Watch
y3 = y2 + H2 + 14
H3 = 290
lanecard(y3, H3, "3", "Watch", ["Operational", "monitoring across", "all environments"])
sx = gx + 18 + 4 * (sw_ + sg) + sw_ / 2
CW4 = (CWID - 3 * 24) / 4
watch = [
    (
        "i:aws-agentcore",
        "Online evaluation",
        "0074",
        [
            "AgentCore Evaluations scores a",
            "sample of live traces: correctness,",
            "faithfulness, tool choice, and a",
            "tipping-off judge on Claude Opus 5.5.",
        ],
        ("c", "Prod: 10%, after model risk sign-off"),
    ),
    (
        "i:aws-cloudwatch",
        "Alarms",
        "0065",
        [
            "Any tool denial, guardrail or",
            "agreement outside its band, token",
            "cap hits, alerts over 15 minutes,",
            "and SMR deadline alerts based",
            "on reporting urgency.",
        ],
        ("a", "Pages on-call in prod"),
    ),
    (
        "users",
        "Analyst oversight",
        "spec",
        [
            "Acceptance and override rates,",
            "approvals faster than a person",
            "could review, and escalations,",
            "in a monthly model risk report.",
        ],
        ("c", "Re-validated on material change"),
    ),
    (
        "stop",
        "Kill switch",
        "0066",
        [
            "One workflow turns the agents off,",
            "with a 15-second kill switch",
            "propagation target. Analysts work",
            "alerts by hand. The landing zone's",
            "switch is the backstop.",
        ],
        ("c", "Fails closed without fresh flags"),
    ),
]
for i, (k, t, ref, ls, pill) in enumerate(watch):
    x = X0 + i * (CW4 + 24)
    cy = y3 + 14
    ch = H3 - 28
    rect(x, cy, CW4, ch, "#fff", BOR, 8, None, 1.3)
    cardhead(x, cy, CW4, k, t, ref)
    for j, l_ in enumerate(ls):
        text(x + 18, cy + 86 + j * 22, l_, 16, 500, INK if j == 0 else SUB)
    (alert if pill[0] == "a" else control)(
        x + 18, cy + ch - 48, pw(pill[1]), pill[1], *(["bell"] if pill[0] == "a" else [])
    )
lx3 = X0 + 3 * (CW4 + 24) + CW4 / 2
pth(f"M{sx} {sy + sh + 2} V{gy + gh + 7}", head=False)
line(sx, gy + gh + 2, sx, y3 + 10)

# 4 Record
y4 = y3 + H3 + 14
H4 = 236
lanecard(y4, H4, "4", "Record", ["One record per", "alert, kept", "seven years"], None, ("c", "Object lock"))
LCW = 1000
cy = y4 + 14
ch = H4 - 28
rect(X0, cy, LCW, ch, "#fff", BOR, 8, None, 1.3)
cardhead(X0, cy, LCW, "archive", "For every alert", "spec Assurance 6")
rec = [
    ("hash", "Trace ID", None),
    ("handoff", "Every handoff", None),
    ("plug", "Tool calls", None),
    ("bot", "Model calls", "masked"),
    ("tag", "Versions used", None),
    ("check", "Checker's verdict", None),
    ("user", "Analyst's decision", "time and reason"),
]
rc = (LCW - 36) / len(rec)
for i, (k, t, s) in enumerate(rec):
    mx = X0 + 18 + rc * i + rc / 2
    nic(k, mx - 17, cy + 76, 34)
    text(mx, cy + 134, t, 14, 600, INK, "middle")
    if s:
        text(mx, cy + 152, s, 14, 500, SUB, "middle")
text(X0 + 18, cy + ch - 16, "Queryable by alert, customer, agent or version.", 14, 500, SUB)
rx = X0 + LCW + 48
RCW = XR - rx
line(X0 + LCW + 3, cy + ch / 2, rx - 5, cy + ch / 2)
rect(rx, cy, RCW, ch, "#fff", BOR, 8, None, 1.3)
cardhead(rx, cy, RCW, None, "Kept in", "decision 0061")
for j, (ic, a, b) in enumerate(
    [
        ("i:aws-s3", "Audit bucket, Sydney", "seven-year object lock, compliance mode in prod"),
        ("i:aws-s3", "Melbourne copy", "replicated, 15-minute target, its own key"),
        ("i:aws-cloudwatch", "Run logs", "90 days in prod, on the vended key"),
    ]
):
    row(rx + 18, cy + 70 + j * 46, ic, a, b)

# 5 Map
y5 = y4 + H4 + 14
H5 = 262
lanecard(
    y5, H5, "5", "Map", ["Mapped to", "obligations.", "No compliance", "certification", "implied."], ["→ regulatory.md"]
)
maps = [
    (
        "AML/CTF Act 2006",
        "Reporting",
        ["Internal SMR drafting", "target: 15 minutes. The", "analyst lodges; no tipping", "off; 7-year records"],
    ),
    (
        "AUSTRAC rules",
        "AML/CTF program",
        ["The program covers the", "agents; the compliance", "officer approves their use"],
    ),
    (
        "APRA CPS 234",
        "Security",
        ["Controls enforced outside", "the model. Notifiable", "security incidents", "reported to APRA"],
    ),
    ("APRA CPS 230", "Resilience", ["Manual fallback within", "operational tolerance", "levels"]),
    ("Privacy Act 1988", "Privacy", ["Minimised and masked;", "Australian customer data", "stays in Australia"]),
    ("OWASP LLM Top 10", "AI threats", ["Each threat mapped to", "a control in the", "security spec"]),
]
CW6 = (CWID - 5 * 16) / 6
for i, (tg, t, ls) in enumerate(maps):
    x = X0 + i * (CW6 + 16)
    cy = y5 + 14
    ch = H5 - 28
    rect(x, cy, CW6, ch, "#fff", BOR, 8, None, 1.3)
    mtag(x + 16, cy + 16, tg, right=False)
    text(x + 16, cy + 76, t, 20, 700)
    for j, l_ in enumerate(ls):
        text(x + 16, cy + 106 + j * 22, l_, 16, 500, INK if j == 0 else SUB)

H = y5 + H5 + 46
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)
svg = wrap(
    W,
    H,
    "AML agents: assurance",
    "Agent safety assurance for the AML agents: tested before release, monitored after it and recorded for seven years; an analyst makes every case disposition decision. 1 Prove, on every pull request and push: tested by just check and just test (lint, format and types; generated files current; unit, contract and integration tests; Terraform tests on mocked providers with IAM role checks; workflow and script checks); evaluated by just eval on 500 golden alerts with labels reviewed by senior analysts, against seven release acceptance thresholds (grounding 100%, outcome agreement at least 90%, completeness at least 95%, zero tipping-off failures, zero injection failures across 50 planted alerts, zero missed suspicion, cost and time within budget), and red-teamed with 35 cases (10 injection, 8 reach, 4 tipping-off, 4 evidence, 9 failures), each requiring human disposition. 2 Release through one deploy gate, where any miss goes back as a fix: dev then test on merge, prod after approval and a change record, shadow until the recommended outcome matches the analyst's decision in 80% of alerts over eight weeks, assisted for structuring first, then scale one alert type at a time, each stage signed off by model risk and the compliance officer. 3 Watch, with operational monitoring across all environments: online evaluation with AgentCore Evaluations, CloudWatch alarms that page on-call in prod, including SMR deadline alerts based on reporting urgency, analyst oversight in a monthly model risk report, and a kill switch with a 15-second propagation target that fails closed. 4 Record, for every alert, the trace ID, handoffs, tool calls, masked model calls, versions, the Checker's verdict and the analyst's decision with time and reason, in a Sydney audit bucket under seven-year object lock with a Melbourne copy; run logs 90 days in prod. 5 Map to the AML/CTF Act 2006, AUSTRAC rules, APRA CPS 234 and CPS 230, the Privacy Act 1988 and the OWASP Top 10 for LLM applications. No compliance certification implied.",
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
