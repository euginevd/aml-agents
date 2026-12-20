#!/usr/bin/env python3
"""Draws docs/images/overview.svg, the platform overview.

usage: python3 scripts/diagrams/overview.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/overview.svg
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

# header and legend
text(M, 70, "AML agents: platform overview", 38, 700)
text(
    M,
    104,
    "Secure by design: cloud security from the landing zone, AI security built into the agents, and an analyst makes every case disposition decision.",
    17,
    500,
    SUB,
)
lx = W - M - 560
ly = 78
line(lx, ly - 5, lx + 40, ly - 5)
text(lx + 50, ly, "Keyless deploy (OIDC)", 15, 500, SUB)
dots(lx + 226, ly - 5, lx + 266, ly - 5, head=False)
text(lx + 278, ly, "Applies to all", 15, 600, TEAL)
dash(lx + 412, ly - 5, lx + 452, ly - 5)
text(lx + 464, ly, "Connected", 15, 500, SUB)

# 1 Governed delivery
y1 = 136
h1 = 136
rect(M, y1, W - 2 * M, h1, LANE, LANE, 10)
head(
    M + 20,
    y1 + 40,
    "1",
    "Governed delivery",
    "the first workload vended through ServiceNow; all subsequent infrastructure and agent changes follow governed delivery",
)
steps = [
    ("servicenow", "Request", "ServiceNow", True),
    ("aws-organizations", "Vend accounts", "landing zone, Terraform", False),
    ("github", "Pull request", "GitHub, checks and evals", False),
    ("github", "Review and merge", "GitHub, code owners", True),
    ("terraform", "Plan, approve and apply", "Terraform, GitHub Actions", True),
]
g1 = 44
n1 = len(steps)
cw1 = (W - 2 * M - 40 - (n1 - 1) * g1) / n1
cy1 = y1 + 60
ch1 = 58
for i, (ic, t, sub, gt) in enumerate(steps):
    x = M + 20 + i * (cw1 + g1)
    rect(x, cy1, cw1, ch1, "#fff", TEAL if i == n1 - 1 else BOR, 12, None, 2 if i == n1 - 1 else 1.3)
    img(ic, x + 14, cy1 + 13, 32)
    text(x + 56, cy1 + 25, t, 17, 600)
    text(x + 56, cy1 + 45, sub, 14, 500, SUB)
    if gt:
        shield(x + cw1 - 40, cy1 + 16, 26)
    if i < n1 - 1:
        line(x + cw1 + 3, cy1 + ch1 / 2, x + cw1 + g1 - 5, cy1 + ch1 / 2)
dx = M + 20 + (n1 - 1) * (cw1 + g1) + cw1 / 2

# 2 AWS workload accounts
y2 = y1 + h1 + 60
lw = 230
px = M + 20
colw = W - 2 * M - 40 - lw
rows = [
    (
        "From the landing zone",
        "looked up by name",
        [
            ("aws-account", "Account", "one per environment"),
            ("aws-vpc", "Private VPC", "Sydney subnets"),
            ("aws-iam-role", "Agent roles", "inside the boundary"),
            ("aws-agentcore", "AgentCore Gateway", "one front door"),
            ("aws-bedrock", "Inference profile", "Australian processing only"),
            ("aws-kms", "KMS key", "data at rest"),
        ],
    ),
    (
        "Six agents",
        "one Runtime each",
        [
            ("aws-agentcore", "Triage", "Claude Haiku 5.5"),
            ("aws-agentcore", "Diligence", "Claude Sonnet 5.5"),
            ("aws-agentcore", "Transactions", "Claude Sonnet 5.5"),
            ("aws-agentcore", "Screening", "Claude Sonnet 5.5"),
            ("aws-agentcore", "Drafter", "Claude Sonnet 5.5"),
            ("aws-agentcore", "Checker", "Claude Opus 5.5"),
        ],
    ),
    (
        "Tools and knowledge",
        "Read-only, scoped|to one alert",
        [
            ("aws-lambda", "Nine tools", "MCP target on the Gateway"),
            ("aws-agentcore", "Cedar policy", "checked outside the model"),
            ("aws-dynamodb", "Run grants", "scope per agent and round"),
            ("aws-bedrock", "Knowledge base", "AML program, AUSTRAC"),
            ("aws-s3", "S3 Vectors", "approved knowledge only;|no customer data"),
        ],
    ),
    (
        "Workflow",
        "controlled path to the analyst",
        [
            ("aws-eventbridge", "Intake", "alert.assigned event"),
            ("aws-step-functions", "Workflow", "Step Functions"),
            ("aws-lambda", "Step Lambdas", "one per step"),
            ("aws-bedrock", "Guardrails", "a profile per agent"),
            ("aws-bedrock", "Prompts", "numbered versions"),
            ("aws-appconfig", "Flags", "kill switch per agent"),
        ],
    ),
    (
        "Records",
        "and operations",
        [
            ("aws-s3", "Audit record", "seven-year object lock"),
            ("aws-s3", "Artefacts", "prompts, flags, knowledge"),
            ("aws-ecr", "Agent images", "signed, scanned"),
            ("aws-cloudwatch", "Alarms", "dashboard, SMR deadline"),
            ("aws-s3", "Melbourne copies", "15-minute replication target"),
        ],
    ),
]
rowh = 122
hdr = 96
top = y2 + 62 + hdr
bar = 110
h2 = 62 + hdr + len(rows) * rowh + 24 + bar
rect(M, y2, W - 2 * M, h2, "#fff", TEAL, 10, None, 2.4)
head(
    M + 20,
    y2 + 40,
    "2",
    "AWS workload accounts",
    "infra/   the app uses what the landing zone vends, looked up by name, without changing it",
)
py = y2 + 62
chh = h2 - 82 - bar
cx = px + lw
rect(cx + 5, py, colw - 10, chh, "#FFF6E8", "#EDC27E", 10, None, 1.6)
img("aws", cx + 24, py + 16, 44)
text(cx + 80, py + 44, "AWS", 24, 700)
text(cx + 80, py + 70, "amla-dev, amla-test and amla-prod, one Terraform state each", 14, 500, SUB)
rx = cx + colw - 24
for lab in ["Melbourne", "Sydney"]:
    w_ = len(lab) * 7.6 + 40
    rx -= w_
    rect(rx, py + 26, w_, 28, "#fff", "#EDC27E", 14, None, 1.4)
    o.append(f'<circle cx="{rx + 15}" cy="{py + 40}" r="4" fill="{TEAL}"/>')
    text(rx + 26, py + 45, lab, 14, 600)
    rx -= 8
text(cx + colw - 24, py + 76, "primary and recovery regions", 14, 500, SUB, "end")
for r, (a, b, cells) in enumerate(rows):
    ry = top + r * rowh
    o.append(f'<line x1="{px}" y1="{ry - 6}" x2="{px + lw - 18}" y2="{ry - 6}" stroke="{RULE}"/>')
    o.append(f'<line x1="{cx + 24}" y1="{ry - 6}" x2="{cx + colw - 24}" y2="{ry - 6}" stroke="#00000014"/>')
    if r in (0, 1):
        text(px + 4, ry + 14, "VENDED" if r == 0 else "BUILT HERE", 14, 600, TEAL, mono=True, ls="0.4")
    text(px + 4, ry + 40, a, 19, 700)
    for j, part in enumerate(b.split("|")):
        text(px + 4, ry + 64 + j * 22, part, 16, 500, SUB)
    if a == "Workflow":
        text(px + 4, ry + 86, "→ see workflow image", 14, 600, TEAL)
    cell = (colw - 48) / 6
    for k, (h, t, s) in enumerate(cells):
        mx = cx + 24 + cell * k + cell / 2
        img(h, mx - 22, ry + 6, 44)
        text(mx, ry + 72, t, 16, 600, INK, "middle")
        for j, part in enumerate(s.split("|")):
            text(mx, ry + 93 + j * 18, part, 14, 500, SUB, "middle")
# landing zone guardrails, applied to the account from below
by = py + chh + 36
bh = 64
text(px + 4, by + 26, "Guardrails", 19, 700)
text(px + 4, by + 50, "from the landing zone", 16, 500, SUB)
rect(cx + 5, by, colw - 10, bh, TINT, TEAL, 10, None, 1.6)
shield(cx + 22, by + 16, 32)
text(cx + 70, by + 27, "Landing zone guardrails", 18, 700)
text(cx + 70 + 230, by + 27, "GR-06, GR-09, GR-13", 14, 600, TEAL, mono=True)
text(
    cx + 70,
    by + 50,
    "Approved Bedrock models only, called through VPC endpoints; logging protected against unauthorised changes; no long-lived deployment credentials.",
    16,
    500,
    INK,
)
for f in (0.25, 0.5, 0.75):
    ax = cx + colw * f
    line(ax, by - 2, ax, py + chh + 6)
line(dx, y1 + h1, dx, y2 - 4)
_t = "Keyless deploy (OIDC)"
tag(dx - 14 - (len(_t) * 7.8 + 18), y1 + h1 + 16, _t, anchor="start", mono=False, size=14)

# 3 Secure by design (left) and 4 The bank (right)
y3 = y2 + h2 + 64
h3 = 614
gap = 24
w3 = 1130
x4 = M + w3 + gap
w4 = W - M - x4
rect(M, y3, w3, h3, TINT, TEAL, 10, None, 1.6)
head(
    M + 20,
    y3 + 40,
    "3",
    "Secure by design",
    "agents propose, people decide; security controls enforced outside the model",
)
gx3 = M + w3 / 2
dots(gx3, y3 - 4, gx3, y2 + h2 + 6)
tag(gx3 + 12, y2 + h2 + 18, "applies to every account", anchor="start", mono=False, size=14, fill=PAPER)
gc = [
    (
        "shield",
        "The analyst decides",
        "decisions 0003, 0004",
        ["Agents recommend. Only an analyst", "lodges, closes or escalates."],
    ),
    (
        "lock",
        "Least privilege",
        "decisions 0049, 0073",
        ["Read-only tools, scoped to one alert", "by a run grant and Cedar."],
    ),
    (
        "bot",
        "Untrusted inputs and outputs",
        "decisions 0050, 0081",
        ["Records quoted as data, guardrails on", "every model call, facts checked in code."],
    ),
    (
        "key",
        "Keyless everywhere",
        "decisions 0076, 0080",
        ["Each agent has its own workload", "identity and role. No long-lived", "workload credentials."],
    ),
    (
        "noweb",
        "Private by default",
        "platform spec 7",
        ["No internet route. Bedrock and", "AgentCore through endpoints only."],
    ),
    (
        "archive",
        "Evidence by default",
        "decision 0061",
        ["Tool calls, model interactions and", "decisions recorded in immutable", "audit storage for seven years."],
    ),
    (
        "stop",
        "Kill switch",
        "decision 0066",
        [
            "Prevents further agent execution at",
            "the next workflow step. Run grants",
            "expire or are revoked after each",
            "step; alerts go to the analyst.",
        ],
    ),
    ("spec", "Prompts in Git", "decision 0009", ["Reviewed by pull request, published", "as numbered versions."]),
    ("scale", "Control mappings", "docs/guides/regulatory.md", None),
]
cw3 = (w3 - 40 - 2 * 14) / 3
ch3 = 168
for i, (k, t, pth_, ls) in enumerate(gc):
    x = M + 20 + (i % 3) * (cw3 + 14)
    y = y3 + 62 + (i // 3) * (ch3 + 14)
    card(x, y, cw3, ch3, stroke=TBOR)
    if k == "shield":
        shield(x + 14, y + 12, 28)
    else:
        nic(k, x + 15, y + 12, 26)
    text(x + 52, y + 33, t, 18, 700)
    text(x + 16, y + 56, pth_, 14, 600, TEAL, mono=True)
    if k == "scale":
        for j, l in enumerate(
            [
                "Mapped to the AML/CTF Act, CPS 230,",
                "CPS 234, Privacy Act, OWASP LLM Top 10.",
                "No compliance certification implied.",
            ]
        ):
            text(x + 16, y + 82 + j * 21, l, 16, 500, INK if j == 0 else SUB)
    else:
        for j, l in enumerate(ls):
            text(x + 16, y + 82 + j * 21, l, 16, 500, INK if j == 0 else SUB)

rect(x4, y3, w4, h3, LANE, MUTE, 10, "6 6", 1.4)
head(x4 + 20, y3 + 40, "4", "The bank", "")
text(x4 + 20, y3 + 64, "Agents reach its systems only through the Gateway", 16, 500, SUB)
sx = x4 + w4 / 2
dash(sx, y3 - 2, sx, y2 + h2 + 4)
tag(sx + 12, y2 + h2 + 18, "connected", anchor="start", mono=False, size=14, fill=PAPER)
groups = [
    (
        "BANK SYSTEMS",
        [
            ("case", "Case system", "alerts, decisions"),
            ("bank", "Core banking", "accounts"),
            ("idcard", "Customer and KYC", "identity, risk"),
            ("search", "Screening", "sanctions, media"),
        ],
    ),
    (
        "PEOPLE",
        [
            ("user", "Analyst", "case decisions"),
            ("people", "Compliance", "owns the program"),
            ("i:entra-id", "Identity", "Entra ID"),
            ("i:github", "Code owners", "GitHub"),
        ],
    ),
]
gy = y3 + 82
gh = 146
for i, (t, items) in enumerate(groups):
    y = gy + i * (gh + 10)
    rect(x4 + 20, y, w4 - 40, gh, "#fff", BOR, 8, None, 1.2)
    text(x4 + 36, y + 24, t, 14, 600, SUB, mono=True, ls="0.4")
    cell = (w4 - 40 - 20) / 4
    for k, (h, lab, sub) in enumerate(items):
        mx = x4 + 30 + cell * k + cell / 2
        if h.startswith("i:"):
            img(h[2:], mx - 20, y + 44, 40)
        else:
            nic(h, mx - 19, y + 46, 38)
        text(mx, y + 108, lab, 14, 600, INK, "middle")
        text(mx, y + 127, sub, 14, 500, SUB, "middle")
yy = gy + 2 * (gh + 10)
rect(x4 + 20, yy, w4 - 40, h3 - (yy - y3) - 20, "#fff", BOR, 8, None, 1.2)
nic("dc", x4 + 36, yy + 12, 30)
text(x4 + 78, yy + 25, "On-premises systems over private connectivity", 16, 700)
text(x4 + 78, yy + 45, "stubs over synthetic data in dev and test", 16, 500, SUB)

H = y3 + h3 + 46
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)
svg = wrap(
    W,
    H,
    "AML agents: platform overview",
    "Secure by design AML agents on AWS. 1 Governed delivery: the first workload vended through ServiceNow; all subsequent infrastructure and agent changes follow governed delivery: request with business approval, account vending by the landing zone, pull request, checks and evals, review and merge, then a keyless deploy through GitHub Actions and OIDC with a person approving prod. 2 AWS workload accounts amla-dev, amla-test and amla-prod, built in Sydney with copies in Melbourne. Vended by the landing zone and looked up by name: the account, a private VPC, agent roles inside the permissions boundary, AgentCore Gateway, the inference profile and the KMS key. Built here: six agents on AgentCore Runtime (Triage on Claude Haiku 5.5, Diligence, Transactions, Screening and Drafter on Claude Sonnet 5.5, Checker on Claude Opus 5.5, all on Australian inference profiles); nine read-only tools in Lambda on the Gateway with Cedar policy and run grants in DynamoDB; a Bedrock knowledge base on S3 Vectors; an EventBridge intake, Step Functions with a Lambda per step, Bedrock Guardrails, versioned prompts and AppConfig flags with a kill switch; an audit record under seven-year object lock, artefacts, signed agent images in ECR, CloudWatch alarms and Melbourne copies. Landing zone guardrails apply to every account: approved Bedrock models only, called through VPC endpoints (GR-13), logging protected against unauthorised changes (GR-06) and no long-lived deployment credentials (GR-09). 3 Secure by design, with security controls enforced outside the model: the analyst makes every case disposition decision, least privilege, untrusted inputs and outputs, keyless identities, private by default, evidence by default, a kill switch, prompts in Git, and control mappings, with no compliance certification implied, to the AML/CTF Act, CPS 230, CPS 234, the Privacy Act and the OWASP Top 10 for LLM applications. 4 The bank: the case system, core banking, customer and KYC and screening systems, the analyst, compliance officer, Entra ID and code owners, reached only through the Gateway; on-premises systems over private connectivity.",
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
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "docs/images/overview.svg")
open(out, "w").write(svg)
