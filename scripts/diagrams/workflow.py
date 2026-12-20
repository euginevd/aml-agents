#!/usr/bin/env python3
"""Draws docs/images/workflow.svg, how an alert moves through the workflow.

usage: python3 scripts/diagrams/workflow.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/workflow.svg
Style and sources: scripts/diagrams/README.md. Fonts are Geist (SIL OFL 1.1).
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

AMB_F = "#FBF1E1"
AMB_S = "#E2B66C"
AMB_T = "#7A5410"
AMB_L = "#C98A2B"


def warn(x, y, s=18, c=AMB_T):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 2 21h20z"/><path d="M12 10v5M12 18h.01"/></g>'
    )


def fail(x, y, w, label):
    rect(x, y, w, 32, AMB_F, AMB_S, 16, None, 1.2)
    warn(x + 10, y + 7)
    text(x + 36, y + 21, label, 14, 600, AMB_T)


def amber(d):
    o.append(
        f'<path d="{d}" fill="none" stroke="{AMB_L}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="7 5" marker-end="url(#am)"/>'
    )


def box(x, y, w, h, n, title, hl=False):
    rect(x, y, w, h, "#fff", TEAL if hl else BOR, 8, None, 2.2 if hl else 1.3)
    if n:
        circ(x + 28, y + 30, n, 15)
        text(x + 52, y + 36, title, 18, 700)
    else:
        text(x + 16, y + 36, title, 18, 700)
    o.append(f'<line x1="{x + 16}" y1="{y + 56}" x2="{x + w - 16}" y2="{y + 56}" stroke="{RULE}"/>')


def lines(x, y, ls, size=16, col=INK, gap=23, w=500):
    for j, s_ in enumerate(ls):
        text(x, y + j * gap, s_, size, w, col)


def agent(x, y, name, model):
    img("aws-agentcore", x, y, 28)
    text(x + 38, y + 13, name, 16, 700)
    text(x + 38, y + 31, model, 14, 500, SUB)


def tool(x, y, s):
    return chip(x, y, s, w=len(s) * 8.45 + 18, fill=TINT, stroke=TBOR, col=TEAL) + 6


# header and legend
TITLE = "AML agents: alert workflow"
text(M, 70, TITLE, 38, 700)
text(
    M,
    104,
    "Secure by design: a human decision gate. Step Functions runs six agents on a fixed path, and an analyst makes every case disposition decision.",
    18,
    500,
    SUB,
)
lx = W - M - 640
ly = 50
gate(lx, ly, 164, "Analyst decision")
fail(lx + 178, ly, 136, "Failure path")
line(lx + 332, ly + 16, lx + 380, ly + 16)
text(lx + 390, ly + 21, "Main flow", 14, 500, SUB)
line(lx + 476, ly + 16, lx + 524, ly + 16, dash="7 5")
text(lx + 534, ly + 21, "Loop back", 14, 500, SUB)

# lanes and columns
LW = 184
X0 = M + LW + 12
GAP = 22
CWS = [168, 184, 380, 184, 196, 0]
CWS[5] = W - M - 10 - X0 - sum(CWS[:5]) - 5 * GAP


def colx(c):
    return X0 + sum(CWS[:c]) + c * GAP


def cw(c):
    return CWS[c]


L1, H1 = 132, 270
L2, H2 = L1 + H1 + 14, 490
L3, H3 = L2 + H2 + 14, 132
lanes = [
    (L1, H1, "The bank", ["Case system and", "the analyst"], "n:case"),
    (L2, H2, "AWS", ["Step Functions", "and AgentCore,", "in Sydney"], "aws"),
    (L3, H3, "Records", ["→ assurance image"], "aws-s3"),
]
for ly_, lh, name, sub, ic in lanes:
    rect(M, ly_, W - 2 * M, lh, LANE, LANE, 10)
    rect(M + 10, ly_ + 10, LW - 10, lh - 20, TINT, TBOR, 8)
    if ic.startswith("n:"):
        nic(ic[2:], M + 26, ly_ + 28, 44)
    elif ic == "aws":
        img2("aws", M + 26, ly_ + 24, 56, 40)
    else:
        img(ic, M + 26, ly_ + 26, 44)
    if lh > 200:
        text(M + 26, ly_ + 106, name, 24, 700)
        lines(M + 26, ly_ + 134, sub, 16, SUB, 22)
    else:
        text(M + 82, ly_ + 58, name, 24, 700)
        lines(M + 26, ly_ + 96, sub, 14, TEAL, 22, 600)

# 1 The bank: alert assigned, the manual path, the analyst decides
by = L1 + 14
bh = H1 - 28
x = colx(0)
box(x, by, cw(0), bh, "1", "Assigned")
lines(
    x + 16,
    by + 84,
    ["The case system", "assigns an alert", "to an analyst. Its", "event starts one", "run for that alert."],
)
img("aws-eventbridge", x + 14, by + bh - 42, 22)
text(x + 42, by + bh - 25, "alert.assigned", 14, 400, TEAL, mono=True)

mx = colx(1)
mw = colx(4) + cw(4) - mx
mh = bh
my = by
rect(mx, my, mw, mh, AMB_F, AMB_S, 8, "7 5", 1.4)
warn(mx + 16, my + 16, 24)
text(mx + 50, my + 36, "Failures route the alert to manual investigation", 18, 700)
lines(
    mx + 16,
    my + 70,
    [
        "If a step fails, the 15-minute budget runs out or the kill switch is on, the workflow takes the manual path:",
        "the analyst gets the alert with a banner saying what's missing, and works it by hand. A check that wasn't",
        "done shows as a banner too, never as nothing found. The SMR deadline clock never pauses for the agents.",
    ],
    16,
    INK,
    23,
)
text(mx + 16, my + mh - 52, "ROUTES TO MANUAL INVESTIGATION WHEN", 14, 600, AMB_T, mono=True, ls="0.4")
fx = mx + 16
for s_ in [
    "A step fails",
    "Out of time",
    "Kill switch on",
    "Alert type off",
    "Model unavailable",
    "Triage has no plan",
]:
    fw = len(s_) * 7.4 + 24
    rect(fx, my + mh - 38, fw, 26, "#fff", AMB_S, 13, None, 1.2)
    text(fx + fw / 2, my + mh - 20, s_, 14, 600, AMB_T, "middle")
    fx += fw + 8

ax = colx(5)
aw = cw(5)
box(ax, by, aw, bh, "8", "Human decision", hl=True)
outs = [
    ("Approve", "and lodge the SMR in AUSTRAC Online"),
    ("Close", "with a reason"),
    ("Escalate", "to the investigator queue"),
]
for k, (a, b) in enumerate(outs):
    yy = by + 84 + k * 42
    text(ax + 16, yy, a, 16, 700)
    text(ax + 16, yy + 19, b, 14, 500, SUB)
gate(ax + 12, by + bh - 46, aw - 24, "Bound to the alert and draft hash")

# 2 AWS: the workflow and the agents
wy = L2 + 14
wh = H2 - 66
mid = wy + 30
x = colx(0)
box(x, wy, cw(0), wh, "2", "Intake")
img("aws-step-functions", x + 16, wy + 72, 28)
text(x + 54, wy + 91, "Workflow", 16, 700)
lines(x + 16, wy + 134, ["Checks the event,", "claims one run per", "alert, then reads", "the switches."])
lines(x + 16, wy + 240, ["Kill switch or", "alert type off:", "straight to the", "manual path."], 14, SUB, 20)

x = colx(1)
box(x, wy, cw(1), wh, "3", "Triage")
agent(x + 16, wy + 70, "Triage", "Claude Haiku 5.5")
lines(x + 16, wy + 134, ["Names the typology", "and sets the", "evidence plan."])
lines(
    x + 16,
    wy + 216,
    ["The workflow hands", "it the alert, a", "customer summary", "and typology guides.", "No tools of its own."],
    14,
    SUB,
    20,
)

x = colx(2)
w_ = cw(2)
box(x, wy, w_, wh, "4", "Investigate")
text(x + 160, wy + 36, "in parallel, up to three rounds", 14, 500, SUB)
inv = [
    ("Diligence", [["customer_lookup", "linked_parties"]]),
    ("Transactions", [["account_lookup", "transaction_query"], ["transaction_summary", "trace_flow"]]),
    ("Screening", [["screen_party", "screen_counterparty"], ["media_search"]]),
]
yy = wy + 68
for name, rows_ in inv:
    img("aws-agentcore", x + 16, yy, 28)
    text(x + 54, yy + 20, name, 16, 700)
    text(x + 54 + len(name) * 8.9 + 8, yy + 20, "Claude Sonnet 5.5", 14, 500, SUB)
    for r_, row_ in enumerate(rows_):
        tx = x + 54
        for t_ in row_:
            tx += tool(tx, yy + 32 + r_ * 30, t_)
    yy += 30 * len(rows_) + 40
text(x + 16, yy + 10, "Leads found in one round go to all three in the next.", 14, 500, SUB)
gy = wy + wh - 72
rect(x + 12, gy, w_ - 24, 64, TINT, TEAL, 8, None, 1.4)
shield(x + 24, gy + 18, 28)
text(x + 62, gy + 27, "AgentCore Gateway", 16, 700, TEAL)
text(x + w_ - 24, gy + 27, "→ trust image", 14, 600, TEAL, "end", mono=True)
text(x + 62, gy + 48, "Cedar and run grants: read-only tools", 14, 500, SUB)

x = colx(3)
box(x, wy, cw(3), wh, "5", "Draft")
agent(x + 16, wy + 70, "Drafter", "Claude Sonnet 5.5")
lines(
    x + 16,
    wy + 134,
    ["Recommends lodge,", "close or escalate,", "then writes the SMR", "narrative or a", "closure rationale."],
)
lines(
    x + 16,
    wy + 266,
    ["Sees validated", "findings only. Every", "factual claim", "references supporting", "evidence."],
    14,
    SUB,
    20,
)

x = colx(4)
box(x, wy, cw(4), wh, "6", "Check")
lines(x + 16, wy + 84, ["Code validates", "amounts and dates", "against source", "records."])
agent(x + 16, wy + 176, "Checker", "Claude Opus 5.5")
lines(x + 16, wy + 238, ["Judges completeness", "and tipping-off risk."])
lines(
    x + 16,
    wy + 296,
    ["A fail goes back to the", "Drafter, at most twice,", "then to the analyst", "marked checker failed."],
    14,
    SUB,
    20,
)
fail(x + 12, wy + wh - 46, cw(4) - 24, "Fail: redraft")

x = colx(5)
box(x, wy, cw(5), wh, "7", "Hand over")
lines(
    x + 16,
    wy + 84,
    [
        "Saves the case package to the",
        "case system: ready, incomplete",
        "or checker failed. Then it waits",
        "for the analyst.",
    ],
)
lines(
    x + 16,
    wy + 196,
    [
        "The package holds the findings, the",
        "draft, the verdict, every agent, prompt",
        "and model version, and a banner for",
        "anything missing.",
        "",
        "Before the statutory SMR deadline,",
        "with escalation thresholds based on",
        "reporting urgency, an alarm escalates",
        "any undecided alert to the team",
        "leader, so the SMR is lodged on time.",
    ],
    14,
    SUB,
    20,
)

# main flow
fy = wy + 30
for c in range(5):
    line(colx(c) + cw(c) + 3, fy, colx(c + 1) - 6, fy)
cx0 = colx(0) + cw(0) / 2
line(cx0, by + bh + 2, cx0, wy - 6)
cx5 = colx(5) + cw(5) / 2
line(cx5, wy - 2, cx5, by + bh + 6)
# fail: back to the Drafter
lx1 = colx(4) + 50
lx2 = colx(3) + cw(3) - 50
lb = wy + wh + 34
pth(
    f"M{lx1} {wy + wh + 2} V{lb - 10} Q{lx1} {lb} {lx1 - 10} {lb} H{lx2 + 10} Q{lx2} {lb} {lx2} {lb - 10} V{wy + wh + 8}",
    dash="7 5",
)
# any failure: the manual path
for c in range(1, 5):
    ux = colx(c) + cw(c) / 2
    amber(f"M{ux} {wy - 2} V{my + mh + 6}")
text(colx(1) + cw(1) / 2 + 10, wy - 4, "any failure", 14, 600, AMB_T, mono=True)
amber(f"M{mx + mw + 2} {my + mh / 2} H{ax - 6}")

# 3 Records: one shared bar, fed by each step
ry0 = L3 + 14
rh = H3 - 28
rect(colx(0), ry0, W - M - 10 - colx(0), rh, "#fff", BOR, 8, None, 1.3)
text(colx(0) + 16, ry0 + 34, "Each step writes", 16, 700)
lines(colx(0) + 16, ry0 + 58, ["its document to the", "run's audit record"], 14, SUB, 20)
recs = ["plan.json", "findings/", "draft-n.json", "verdict-n.json", "package.json"]
for c, f_ in enumerate(recs, start=1):
    cx_ = colx(c) + cw(c) / 2
    line(cx_, wy + wh + 2, cx_, ry0 - 6)
    img("aws-s3", cx_ - 13, ry0 + 14, 26)
    text(cx_, ry0 + 64, f_, 14, 600, TEAL, "middle", mono=True)
text(colx(5) + cw(5) / 2, ry0 + 84, "then audit.json, the decision", 14, 500, SUB, "middle")

H = L3 + H3 + 46
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)
svg = wrap(
    W,
    H,
    TITLE,
    "How one AML alert moves through the workflow to the analyst. 1 The case system assigns an alert to an analyst and its alert.assigned event starts one run. 2 Intake, in the Step Functions workflow, checks the event, claims one run per alert and reads the switches. 3 Triage on Claude Haiku names the typology and sets the evidence plan from the alert, a customer summary and typology guides, with no tools of its own. 4 Diligence, Transactions and Screening on Claude Sonnet investigate in parallel for up to three rounds, with read-only tools through AgentCore Gateway for this alert only; leads from one round go to all three in the next. 5 The Drafter on Claude Sonnet recommends lodge, close or escalate and writes the SMR narrative or a closure rationale from validated findings, every factual claim referencing supporting evidence. 6 Code validates amounts and dates against source records, then the Checker on Claude Opus judges completeness and tipping-off risk; a fail goes back to the Drafter at most twice, then to the analyst marked checker failed. 7 The workflow saves the case package to the case system with a status of ready, incomplete or checker failed and waits for the analyst; before the statutory SMR deadline, with escalation thresholds based on reporting urgency, an alarm escalates any undecided alert to the team leader. 8 The analyst approves and lodges in AUSTRAC Online, closes with a reason, escalates to the investigator queue, or rejects the draft and works it by hand; the decision is bound to the alert and the draft hash. Failures route the alert to manual investigation, with a banner saying what's missing. Each step writes its document to the run's audit record: the plan, findings, drafts, verdicts, the case package and the decision.",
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
svg = svg.replace(
    "</marker></defs>",
    f'</marker><marker id="am" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="17" markerHeight="17" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{AMB_L}"/></marker></defs>',
    1,
)
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "docs/images/workflow.svg")
open(out, "w").write(svg)
