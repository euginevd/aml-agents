#!/usr/bin/env python3
"""Draws docs/images/network.svg, the app's own network: one workload VPC per account and its private paths.

usage: python3 scripts/diagrams/network.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/network.svg
Style and sources: scripts/diagrams/README.md. Fonts are Geist (SIL OFL 1.1).
Sources: infra/network.tf, docs/spec/technology.md section 7, decisions 0041 and 0063, and the landing zone's
modules/aws/team-vpc, network-hub and network-core (euginevd/landing-zones).
"""

import base64
import html
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
IC = str(HERE / "icons") + "/"
F = str(HERE / "fonts") + "/"

INK = "#111716"
MUTE = "#5B6663"
RULE = "#DDE3E0"
TEAL = "#0B6B74"
SLATE = "#3F4A47"
PAPER = "#F6F7F5"
BOR = "#BFCAC6"
SUB = "#3F4A47"
TINT = "#EEF5F5"
TBOR = "#B9D6D8"
LANE = "#ECF0EE"
AWS_BG = "#FFF6E8"
AWS_BOR = "#EDC27E"
W = 1800
M = 40
o = []


def icon(h):
    return "data:image/svg+xml;base64," + base64.b64encode(open(IC + h + ".svg", "rb").read()).decode()


def font(n):
    return base64.b64encode(open(F + n, "rb").read()).decode()


def e(s):
    return html.escape(s, quote=True)


def text(x, y, s, size=16, w=500, fill=INK, anchor="start", mono=False, ls=None):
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
    "case": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h10M7 17h6"/>',
    "bank": '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',
    "idcard": '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="11" r="2.5"/><path d="M4.5 17a3.5 3.5 0 0 1 7 0M14 10h5M14 14h4"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8"/>',
    "noweb": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/><path d="M4 4l16 16"/>',
    "dns": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="12" cy="19" r="2.5"/><path d="M6 8.5v1.5a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V8.5M12 13v3.5"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "flask": '<path d="M9 2h6M10 2v7L4.5 19a2 2 0 0 0 1.8 3h11.4a2 2 0 0 0 1.8-3L14 9V2"/><path d="M7 15h10"/>',
    "in": '<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><path d="m10 17 5-5-5-5M15 12H3"/>',
}


def nic(k, x, y, s=26, c=TEAL):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{c}" stroke-width="{1.6 / sc if sc < 1 else 1.6}" stroke-linecap="round" stroke-linejoin="round">{P[k]}</g>'
    )


def wrap(W, H, title, desc):
    fonts = "".join(
        f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/woff2;base64,{font(fn)}) format('woff2');}}"
        for fam, wt, fn in [
            ("Geist", 400, "Geist-Regular.woff2"),
            ("Geist", 500, "Geist-Medium.woff2"),
            ("Geist", 600, "Geist-SemiBold.woff2"),
            ("Geist", 700, "Geist-Bold.woff2"),
            ("Geist Mono", 400, "GeistMono-Regular.woff2"),
        ]
    )
    mk = "".join(
        f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="{o_}"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
        for i, c, o_ in [("ah", TEAL, "auto"), ("ahs", TEAL, "auto-start-reverse"), ("ahk", SLATE, "auto")]
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>{e(title)}</title>
<desc>{e(desc)}</desc>
<defs><style>{fonts}</style>{mk}</defs>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
{"".join(o)}
</svg>'''


def rp(pts, r=10):
    """A path through the points with each bend rounded at radius r."""
    d = f"M{pts[0][0]} {pts[0][1]}"
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]

        def toward(a, b, k):
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            n = max(abs(dx), abs(dy)) or 1
            k = min(k, n / 2)
            return (a[0] + dx / n * k, a[1] + dy / n * k)

        p1 = toward((x1, y1), (x0, y0), r)
        p2 = toward((x1, y1), (x2, y2), r)
        d += f" L{p1[0]} {p1[1]} Q{x1} {y1} {p2[0]} {p2[1]}"
    return d + f" L{pts[-1][0]} {pts[-1][1]}"


def pth(pts, dash=None, both=False, head=True, sw=2.4, c=TEAL):
    """An arrow along the points: 2.4px, round caps and joins, rounded bends, 12px head in the line's colour."""
    d = rp(pts) if isinstance(pts, list) else pts
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    k = "k" if c != TEAL else ""
    ms = ' marker-start="url(#ahs)"' if both else ""
    me = f' marker-end="url(#ah{k})"' if head else ""
    o.append(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{ds}{ms}{me}/>'
    )


def line(x1, y1, x2, y2, **kw):
    pth([(x1, y1), (x2, y2)], **kw)


def circ(x, y, n, r=16):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{TEAL}"/>')
    text(x, y + 6, n, 16, 700, "#fff", "middle")


def shield(x, y, s=18, c=TEAL, fill=TINT):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="{fill}" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m9 12 2 2 4-4" fill="none"/></g>'
    )


def gate(x, y, w, lines):
    """Teal control pill with a shield; one or two lines."""
    h = 34 if len(lines) == 1 else 52
    rect(x, y, w, h, TINT, TEAL, 17, None, 1.6)
    shield(x + 10, y + h / 2 - 11, 22)
    for j, l in enumerate(lines):
        text(x + 40, y + 22 + j * 18 - (0 if len(lines) == 1 else 0), l, 14, 600, TEAL)
    return h


def tag(x, y, s, anchor="middle", mono=True, fill="#fff"):
    w = len(s) * (8.6 if mono else 7.8) + 20
    x0 = x - w / 2 if anchor == "middle" else x
    rect(x0, y, w, 26, fill, TBOR, 13)
    text(x0 + w / 2, y + 18, s, 14, 600, TEAL, "middle", mono=mono)
    return w


def head(x, y, n, label, sub=None):
    circ(x + 16, y - 7, n)
    text(x + 42, y, label, 24, 700)
    if sub:
        text(x + 42, y + 26, sub, 16, 500, SUB)


def card(x, y, w, h, hl=False, fill="#fff", stroke=None, dash=None):
    rect(x, y, w, h, fill, stroke or (TEAL if hl else BOR), 8, dash, 2.2 if hl else 1.3)


def item(x, y, w, ic, title, sub, mono_sub=False, isz=40):
    """An icon above a one-line title and a sub-line, centred in a cell of width w."""
    mx = x + w / 2
    img(ic, mx - isz / 2, y, isz)
    text(mx, y + isz + 24, title, 16, 600, INK, "middle")
    for j, part in enumerate(sub.split("|")):
        text(
            mx,
            y + isz + 44 + j * 18,
            part,
            14,
            400 if mono_sub else 500,
            TEAL if mono_sub else SUB,
            "middle",
            mono=mono_sub,
        )


def row(x, y, w, ic, title, sub, isz=36):
    """An icon to the left of a title and sub-line."""
    img(ic, x, y, isz)
    text(x + isz + 14, y + 15, title, 16, 600)
    text(x + isz + 14, y + 35, sub, 14, 500, SUB)


# ---- header and legend ----
TITLE = "AML agents: network"
text(M, 70, TITLE, 38, 700)
text(
    M,
    104,
    "Secure by design: private model access. One private VPC per account, no internet route, models and AWS services through endpoints, the bank through the hub's inspection.",
    18,
    500,
    SUB,
)
lx = W - M - 330
ly = 78
line(lx, ly - 5, lx + 44, ly - 5)
text(lx + 56, ly, "Private traffic", 15, 500, SUB)
line(lx + 196, ly - 5, lx + 240, ly - 5, dash="7 5", both=True)
text(lx + 252, ly, "Hybrid", 15, 500, SUB)

# ---- columns ----
TOP = 140
ax, aw = M, 530  # 1 workload VPC
bx, bw = ax + aw + 64, 310  # 2 hub
cx_, cw = bx + bw + 64, W - M - (bx + bw + 64)  # 3 endpoints and services, 4 the bank
H_MAIN = 876

# 1 Workload VPC ---------------------------------------------------------------------------------------------
rect(ax, TOP, aw, H_MAIN, AWS_BG, AWS_BOR, 10, None, 1.6)
head(ax + 20, TOP + 42, "1", "Workload network", "The spoke: one VPC in each of amla-dev, -test, -prod")
img("aws", ax + aw - 64, TOP + 18, 44)
text(ax + 20, TOP + 98, "amla-<env>-syd-vpc", 14, 400, TEAL, mono=True)
text(ax + 196, TOP + 98, "/22 from the landing zone's IP plan", 14, 500, SUB)

# private subnets, two zones
sx, sy, sw_ = ax + 20, TOP + 120, aw - 40
sh = 400
rect(sx, sy, sw_, sh, "#fff", BOR, 8, "6 5", 1.4)
text(sx + 16, sy + 30, "PRIVATE SUBNETS, TWO ZONES", 14, 600, SUB, mono=True, ls="0.5")
img("aws-vpc", sx + sw_ - 46, sy + 12, 30)
text(sx + 16, sy + 64, "No internet gateway, no NAT. The app adds only", 16, 500, SUB)
text(sx + 16, sy + 84, "its own security group.", 16, 500, SUB)

ry = sy + 104
comp = [
    ("aws-agentcore", "AgentCore Runtime", "six agents, one microVM per session"),
    ("aws-lambda", "Nine tools", "Lambda targets, called by AgentCore Gateway"),
    ("aws-lambda", "Workflow steps", "one Lambda per Step Functions step"),
]
ch = 66
for i, (ic, t, s) in enumerate(comp):
    y = ry + i * (ch + 10)
    card(sx + 16, y, sw_ - 32, ch)
    row(sx + 32, y + 15, sw_ - 64, ic, t, s)
comp_bottom = ry + 3 * (ch + 10) - 10
gy = comp_bottom + 16
gate(sx + 16, gy, sw_ - 32, ["App security group: HTTPS out only, nothing in"])

# gateway endpoints inside the VPC
ey = sy + sh + 24
rect(sx, ey, sw_, 140, "#fff", BOR, 8, None, 1.3)
text(sx + 16, ey + 30, "GATEWAY ENDPOINTS, IN THE VPC", 14, 600, SUB, mono=True, ls="0.5")
img("aws-vpc-endpoints", sx + sw_ - 46, ey + 12, 30)
half = (sw_ - 32) / 2
row(sx + 24, ey + 62, half - 16, "aws-s3", "S3", "audit record, artefacts")
row(sx + 24 + half, ey + 62, half - 16, "aws-dynamodb", "DynamoDB", "run grants")
# subnets to gateway endpoints
line(sx + sw_ / 2, sy + sh, sx + sw_ / 2, ey - 4)

# flow logs strip
fy = ey + 140 + 22
row(ax + 24, fy + 4, aw - 48, "aws-vpc-flow-logs", "VPC flow logs", "supported traffic metadata, to the log archive")

# 2 Hub -------------------------------------------------------------------------------------------------------
rect(bx, TOP, bw, H_MAIN, LANE, BOR, 10, None, 1.3)
head(bx + 20, TOP + 42, "2", "Landing zone hub", "infra-network account")
hy = TOP + 120


def box(x, y, w, h, label, ic, name, lines, hl=False):
    """The landing-zones network box: a mono label, a centred icon, the service name and plain sub-lines."""
    card(x, y, w, h, hl=hl)
    text(x + 16, y + 26, label, 14, 600, TEAL if hl else SUB, mono=True, ls="0.5")
    img(ic, x + w / 2 - 22, y + 40, 44)
    text(x + w / 2, y + 108, name, 16, 600, INK, "middle")
    for j, l in enumerate(lines):
        text(x + w / 2, y + 132 + j * 20, l, 16, 500, SUB, "middle")


bxx, bww = bx + 20, bw - 40
box(bxx, hy, bww, 230, "HUB", "aws-cloud-wan", "Cloud WAN", ["Prod or nonprod segment,", "named private ranges only"])
gate(bxx + 12, hy + 166, bww - 24, ["Prod attachment accepted", "by the network team"])
iy = hy + 230 + 24
box(
    bxx,
    iy,
    bww,
    184,
    "INSPECTION",
    "aws-network-firewall",
    "Network Firewall",
    ["Inspected routing to shared", "endpoints and on-premises,", "with flow and alert logs"],
    hl=True,
)
dy = iy + 184 + 24
box(
    bxx,
    dy,
    bww,
    184,
    "DNS",
    "aws-route53",
    "Route 53 Profile",
    ["Private zones for endpoints,", "forwarding for bank.internal,", "DNS Firewall on the VPC"],
)

# VPC -> Cloud WAN -> inspection
vy = hy + 60
pth([(sx + sw_, vy), (bx + 20 - 4, vy)])
tag(sx + sw_ + 6, vy - 40, "attachment", anchor="start", fill=PAPER)
line(bx + bw / 2, hy + 230, bx + bw / 2, iy - 4)

# 3 Shared endpoints and AWS services ---------------------------------------------------------------------------
H3 = 576
rect(cx_, TOP, cw, H3, AWS_BG, AWS_BOR, 10, None, 1.6)
head(
    cx_ + 20,
    TOP + 42,
    "3",
    "AWS services, through shared endpoints",
    "Interface endpoints in the shared endpoints VPC, Sydney",
)
img("aws", cx_ + cw - 64, TOP + 18, 44)
svc = [
    ("aws-bedrock", "Bedrock", "bedrock-runtime|bedrock-agent-runtime", 186),
    ("aws-agentcore", "AgentCore", "bedrock-agentcore|.gateway|-control", 156),
    ("aws-step-functions", "Step Functions", "states", None),
    ("aws-eventbridge", "EventBridge", "events", None),
    ("aws-appconfig", "AppConfig", "appconfigdata", None),
    ("aws-kms", "KMS", "kms", None),
    ("aws-cloudwatch", "CloudWatch", "logs|monitoring", None),
    ("aws-ecr", "ECR", "ecr.api|ecr.dkr", None),
    ("aws-secrets-manager", "Secrets Manager", "secretsmanager", None),
    ("aws-iam", "STS", "sts", None),
]
gx0 = cx_ + 20
gw = cw - 40
gy0 = TOP + 92
rect(gx0, gy0, gw, 280, "#fff", BOR, 8, None, 1.3)
for r in range(2):
    cells = svc[r * 5 : r * 5 + 5]
    fixed = sum(c[3] or 0 for c in cells)
    flex = (gw - fixed) / sum(1 for c in cells if not c[3])
    x = gx0
    for ic, t, sub_, w_ in cells:
        w_ = w_ or flex
        item(x, gy0 + 18 + r * 140, w_, ic, t, sub_, mono_sub=True)
        x += w_
gate(gx0, gy0 + 296, gw, ["Bedrock only through VPC endpoints, approved models only (service control policy)"])
text(
    gx0,
    gy0 + 296 + 34 + 28,
    "Inference restricted to Australian processing through the approved inference profile.",
    16,
    500,
    SUB,
)

# the tool call path, with AgentCore Gateway as the enforcement point
ty = gy0 + 392
text(gx0, ty, "TOOL CALL PATH", 14, 600, SUB, mono=True, ls="0.5")
text(gx0 + gw, ty, "then to the bank, through the hub ↓", 14, 600, TEAL, "end")
tg = 36
tw = (gw - 2 * tg) / 3
steps = [
    ("aws-agentcore", "Agent", "in AgentCore Runtime", False),
    ("aws-agentcore", "AgentCore Gateway", "IAM auth, Cedar policy", True),
    ("aws-lambda", "Nine tools", "Lambda, in the VPC", False),
]
for k, (ic, t, sub_, hl) in enumerate(steps):
    x = gx0 + k * (tw + tg)
    card(x, ty + 14, tw, 58, hl=hl)
    img(ic, x + 12, ty + 29, 28)
    text(x + 52, ty + 38, t, 16, 600)
    text(x + 52, ty + 58, sub_, 14, 500, SUB)
    if k < 2:
        line(x + tw + 4, ty + 43, x + tw + tg - 6, ty + 43)

# inspection -> endpoints
ex = bx + bw - 20
pth([(ex, iy + 50), (ex + 35, iy + 50), (ex + 35, TOP + 220), (cx_ - 4, TOP + 220)])

# 4 The bank ------------------------------------------------------------------------------------------------------
by = TOP + H3 + 24
bh = H_MAIN - H3 - 24
rect(cx_, by, cw, bh, LANE, MUTE, 10, "6 6", 1.4)
head(
    cx_ + 20,
    by + 42,
    "4",
    "The bank's on-premises systems",
    "Reached only from Lambdas in the VPC, over HTTPS to bank.internal",
)
# hybrid link card
lkx, lky, lkw = cx_ + 20, by + 84, 270
box(
    lkx,
    lky,
    lkw,
    bh - 104,
    "HYBRID LINK",
    "aws-direct-connect",
    "Direct Connect",
    ["MACsec on supported dedicated", "links, VPN backup"],
)
# bank systems
bsx = lkx + lkw + 50
bsw = cx_ + cw - 20 - bsx
card(bsx, lky, bsw, bh - 104)
text(bsx + 16, lky + 26, "BANK SYSTEMS", 14, 600, SUB, mono=True, ls="0.4")
sysl = [("case", "Case system"), ("bank", "Core banking"), ("idcard", "Customer|and KYC"), ("search", "Screening")]
sc = (bsw - 20) / 4
for k, (ic, lab) in enumerate(sysl):
    mx = bsx + 10 + sc * k + sc / 2
    nic(ic, mx - 17, lky + 40, 34)
    for j, part in enumerate(lab.split("|")):
        text(mx, lky + 100 + j * 18, part, 14, 600, INK, "middle")

# inspection -> hybrid link (one line down the hub's right gutter), hybrid link <-> bank systems
pth([(ex, iy + 110), (ex + 35, iy + 110), (ex + 35, lky + 60), (lkx - 4, lky + 60)])
line(lkx + lkw + 6, lky + 60, bsx - 6, lky + 60, dash="7 5", both=True)

# 5 Notes row ------------------------------------------------------------------------------------------------------
ny = TOP + H_MAIN + 24
notes = [
    (
        "noweb",
        "No internet route",
        [
            "Nothing in the VPC reaches the internet.",
            "No unsolicited inbound network access.",
            "No public workload endpoints.",
        ],
    ),
    (
        "in",
        "Controlled event intake",
        [
            "The case system starts a run with an event",
            "on the intake bus: an authenticated EventBridge",
            "API request, not direct workload ingress.",
        ],
    ),
    (
        "eye",
        "Watched",
        [
            "VPC flow logs and the firewall's flow and",
            "alert logs are kept by the landing zone.",
            "→ logging image in landing-zones",
        ],
    ),
    (
        "flask",
        "Dev and test",
        ["The same network. Stub bank systems sit", "behind a private API that admits only", "this VPC."],
    ),
]
nw = (W - 2 * M - 3 * 20) / 4
nh = 140
for i, (k, t, ls) in enumerate(notes):
    x = M + i * (nw + 20)
    card(x, ny, nw, nh, stroke=TBOR)
    nic(k, x + 16, ny + 16, 26)
    text(x + 54, ny + 37, t, 18, 700)
    for j, l in enumerate(ls):
        text(x + 16, ny + 72 + j * 21, l, 16, 500, INK if j == 0 else SUB)

H = ny + nh + 50
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)

DESC = (
    "The AML agents app's own network on AWS. 1 Workload VPC: one private VPC per account (amla-dev, amla-test, amla-prod), "
    "vended by the landing zone as a /22 from its IP plan, with private subnets in two Sydney zones and no internet gateway or NAT. "
    "AgentCore Runtime runs the six agents and Lambda runs the nine tools and the workflow steps inside it, under one app security "
    "group that allows HTTPS out only and nothing in. S3 and DynamoDB gateway endpoints sit in the VPC. VPC flow logs record supported traffic metadata to the "
    "landing zone's log archive. 2 Landing zone hub: a Cloud WAN attachment in the prod or nonprod segment routes only to named "
    "private ranges; the prod attachment is accepted by the network team. Network Firewall inspects routing to the shared endpoints "
    "and to on-premises. A Route 53 Profile gives private zones for the shared endpoints, forwarding for bank.internal and DNS "
    "Firewall on the VPC. 3 AWS services through shared interface endpoints in Sydney: Bedrock, AgentCore, Step Functions, EventBridge, "
    "AppConfig, KMS, CloudWatch, ECR, Secrets Manager and STS. A service control policy allows Bedrock only through VPC endpoints "
    "and only approved models; inference is restricted to Australian processing through the approved inference profile. Tool calls go from the agent through AgentCore Gateway, with IAM auth and Cedar policy, to the tools Lambda in the VPC. 4 The bank's on-premises systems: Direct Connect, with MACsec on supported dedicated links and VPN backup, "
    "reaches the case system, core banking, customer and KYC and screening over HTTPS. The case system starts runs with an authenticated EventBridge API request "
    "with its own role, never into the VPC. Dev and test use stub bank systems behind a private API that admits only the VPC."
)
svg = wrap(W, H, TITLE, DESC)
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "docs/images/network.svg")
open(out, "w").write(svg)
