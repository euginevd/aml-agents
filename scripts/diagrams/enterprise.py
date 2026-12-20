#!/usr/bin/env python3
"""Draws docs/images/enterprise.svg, where the AML agents sit in the bank, end to end.

usage: python3 scripts/diagrams/enterprise.py, then scripts/diagrams/svg-for-github.py docs/images/enterprise.svg
Style and sources: scripts/diagrams/README.md. Fonts are Geist (SIL OFL 1.1).
"""

import base64
import html
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent.parent / "docs" / "images" / "enterprise.svg"


def icon(h):
    return "data:image/svg+xml;base64," + base64.b64encode((HERE / "icons" / (h + ".svg")).read_bytes()).decode()


def font(n):
    return base64.b64encode((HERE / "fonts" / n).read_bytes()).decode()


INK = "#111716"
SUB = "#3F4A47"
MUTE = "#5B6663"
RULE = "#DDE3E0"
BOR = "#BFCAC6"
TEAL = "#0B6B74"
PAPER = "#F6F7F5"
TINT = "#EEF5F5"
TBOR = "#B9D6D8"
LANE = "#ECF0EE"
AWSF, AWSB = "#FFF6E8", "#EDC27E"
W, M, SW = 1800, 40, 2.4
o = []


def e(s):
    return html.escape(s, quote=True)


def text(x, y, s, size=16, w=400, fill=INK, anchor="start", mono=False):
    fam = "'Geist Mono',ui-monospace,monospace" if mono else "Geist,system-ui,-apple-system,'Segoe UI',sans-serif"
    o.append(
        f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{e(s)}</text>'
    )


def lines(x, y, s, size=14, w=500, fill=SUB, lh=18, anchor="start", mono=False):
    for i, t in enumerate(s.split("|")):
        text(x, y + i * lh, t, size, w, fill, anchor, mono)


def rect(x, y, w, h, fill="#fff", stroke=RULE, r=8, dash=None, sw=1.3):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
    )


def img(h, x, y, s=28):
    o.append(f'<image x="{x}" y="{y}" width="{s}" height="{s}" href="{icon(h)}" preserveAspectRatio="xMidYMid meet"/>')


def line(x1, y1, x2, y2, dash=None, head=True, sw=SW, c=TEAL, both=False):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    mk = ' marker-end="url(#ah)"' if head else ""
    mk += ' marker-start="url(#as)"' if both else ""
    o.append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round"{ds}{mk}/>'
    )


def pth(d, dash=None, head=True, sw=SW, c=TEAL):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    mk = ' marker-end="url(#ah)"' if head else ""
    o.append(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{ds}{mk}/>'
    )


def circ(x, y, n, r=16):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{TEAL}"/>')
    text(x, y + 6, n, 16, 700, "#fff", "middle")


def shield(x, y, s=22):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="{TINT}" stroke="{TEAL}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m9 12 2 2 4-4" fill="none"/></g>'
    )


OUTLINE = {
    "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15.5" r="1.4"/>',
    "pulse": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M5 13h3l2-5 3 9 2-6 1.5 2H19"/>',
    "case": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h10M7 17h6"/>',
    "bank": '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',
    "idcard": '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="11" r="2.5"/><path d="M4.5 17a3.5 3.5 0 0 1 7 0M14 10h5M14 14h4"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8"/>',
}


def outline(k, x, y, s):
    o.append(
        f'<g transform="translate({x},{y}) scale({s / 24})" fill="none" stroke="{TEAL}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{OUTLINE[k]}</g>'
    )


def tile(x, y, w, ic, t, sub):
    rect(x, y, w, 150, "#fff", RULE, 10)
    if ic in OUTLINE:
        rect(x + w / 2 - 26, y + 14, 52, 52, TEAL, TEAL, 10)
        o.append(
            f'<g transform="translate({x + w / 2 - 16},{y + 24}) scale({32 / 24})" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{OUTLINE[ic]}</g>'
        )
    else:
        img(ic, x + w / 2 - 26, y + 14, 52)
    ts = t.split("|")
    ty = y + 102 - (len(ts) - 1) * 10
    for k, tt in enumerate(ts):
        text(x + w / 2, ty + k * 19, tt, 16, 600, INK, "middle")
    text(x + w / 2, ty + 4 + len(ts) * 19, sub, 14, 500, SUB, "middle")


def groups(x, y, w, gs, gap=10, ggap=26):
    n = sum(len(items) for _, items in gs)
    tw = (w - (n - len(gs)) * gap - (len(gs) - 1) * ggap) / n
    for name, items in gs:
        gw = len(items) * tw + (len(items) - 1) * gap
        text(x, y + 14, name, 14, 600, TEAL, mono=True)
        line(x, y + 24, x + gw, y + 24, head=False, sw=1.4, c=TBOR)
        for i, (ic, t, sb) in enumerate(items):
            tile(x + i * (tw + gap), y + 36, tw, ic, t, sb)
        x += gw + ggap
    return tw


def head(x, y, n, label, sub, size=24):
    circ(x + 16, y - 8, n)
    text(x + 42, y, label, size, 700)
    if sub:
        text(x + 42 + len(label) * size * 0.56 + 18, y, sub, 16, 500, SUB)


def tag(x, y, s, filled=False):
    w = len(s) * 8.4 + 22
    rect(x, y, w, 26, TEAL if filled else "#fff", TEAL if filled else TBOR, 13)
    text(x + w / 2, y + 18, s, 14, 600, "#fff" if filled else TEAL, "middle", True)
    return w


def role_pill(xe, y, s):
    w = len(s) * 9.6 + 24
    rect(xe - w, y, w, 30, "#fff", TEAL, 15, None, 1.6)
    text(xe - w / 2, y + 20, s, 16, 400, TEAL, "middle", True)


def label(x, y, s, anchor="start"):
    text(x, y, s, 14, 500, TEAL, anchor, True)


# owner styles
LZS = ("#E1EFF0", "#A9CDD0")
APS = ("#fff", BOR)

# ---- header and legend
text(M, 70, "AML agents: in the enterprise", 38, 700)
text(
    M,
    104,
    "End to end: what the landing zone vends and owns, what the AML agents repo builds and owns, and the enterprise services both rely on.",
    17,
    500,
    SUB,
)
lx, ly = W - M - 690, 60
rect(lx, ly, 34, 22, *LZS, 5)
text(lx + 44, ly + 17, "Landing zone owns", 15, 500, SUB)
rect(lx + 200, ly, 34, 22, *APS, 5)
text(lx + 244, ly + 17, "AML agents owns", 15, 500, SUB)
rect(lx + 390, ly, 34, 22, PAPER, MUTE, 5, "5 4")
text(lx + 434, ly + 17, "Enterprise, not deployed here", 15, 500, SUB)
line(lx + 200, ly + 44, lx + 240, ly + 44)
text(lx + 250, ly + 49, "Keyless deploy (OIDC)", 15, 500, SUB)
line(lx + 450, ly + 44, lx + 490, ly + 44, dash="7 5", head=False)
text(lx + 500, ly + 49, "Connected", 15, 500, SUB)

# ---- 1 Code and delivery
y1 = 150
LW = 250
CX = M + 20 + LW + 20
NC = 5
G = 40
CW = (W - M - 44 - CX - (NC - 1) * G) / NC
CH = 64
rA = y1 + 70
rB = rA + CH + 72
h1 = rB + CH + 24 - y1
rect(M, y1, W - 2 * M, h1, LANE, LANE, 10)
head(
    M + 20,
    y1 + 42,
    "1",
    "Code and delivery",
    "two repos, two teams, one governed path; neither team edits the other's code",
)


def lanecard(y, ic, name, sub, style):
    rect(M + 20, y, LW, CH, *style, 10)
    img(ic, M + 34, y + 14, 30)
    text(M + 74, y + 30, name, 22, 700)
    text(M + 74, y + 50, sub, 14, 500, SUB)


def steps(y, items, style):
    xs = []
    for i, (ic, t, s, gt) in enumerate(items):
        x = CX + i * (CW + G)
        rect(x, y, CW, CH, *style, 10)
        img(ic, x + 14, y + 17, 30)
        text(x + 54, y + 28, t, 17, 600)
        text(x + 54, y + 48, s, 14, 500, SUB)
        if gt:
            shield(x + CW - 32, y + 8, 22)
        if i < len(items) - 1:
            line(x + CW + 4, y + CH / 2, x + CW + G - 6, y + CH / 2)
        xs.append(x)
    return xs


lanecard(rA, "github", "landing-zones", "platform team", LZS)
xa = steps(
    rA,
    [
        ("servicenow", "Request", "business approval", True),
        ("github", "Request and tenants", "amla.yaml, tenants/amla", False),
        ("opa", "Policy checks", "schema, OPA, Checkov", False),
        ("github", "Review and merge", "platform team", True),
        ("terraform", "Plan and apply", "prod after a change record", True),
    ],
    LZS,
)
lanecard(rB, "github", "aml-agents", "AML agents team", APS)
xb = steps(
    rB,
    [
        ("github", "Pull request", "app, infra, prompts, flags", False),
        ("github-actions", "Checks and evals", "just check, test, eval", False),
        ("github", "Review and merge", "code owners", True),
        ("github-actions", "Deploy dev, then test", "on merge", False),
        ("terraform", "Deploy prod", "approval and change record", True),
    ],
    APS,
)
# hand-over bar from Vend to the two deploy steps
vx = xa[4] + CW / 2
dx = xb[3] + CW / 2
G0 = rA + CH
yh = G0 + 38
line(vx, G0 + 4, vx, rB - 6)
pth(f"M{vx} {yh} H{dx + 10} Q{dx} {yh} {dx} {yh + 10} V{rB - 6}")
label(dx - 14, yh - 10, "hands over: account, VPC, roles, boundary", "end")
# landing zone apply leaves the right of Plan and apply and drops down the margin
rx = W - M - 22
ry = rA + CH / 2
pth(f"M{xa[4] + CW + 4} {ry} H{rx - 10} Q{rx} {ry} {rx} {ry + 10} V{y1 + h1 + 74}")
role_pill(rx - 12, y1 + h1 + 18, "lz-deploy role")

# ---- 2 AWS organisation
y2 = y1 + h1 + 80
ax = M
aw = W - 2 * M
AWS_AT = len(o)


def acct(x, y, w, name, hl=False, sub=None):
    h = 64 if sub else 42
    rect(x, y, w, h, "#fff", TEAL if hl else TBOR, 8, None, 2 if hl else 1.2)
    img("aws-account", x + 10, y + 9, 24)
    text(x + 44, y + 27, name, 16 if hl else 15, 600, INK, mono=True)
    if sub:
        text(x + 44, y + 50, sub, 14, 500, SUB)
    return h


# management account and the bus to the OUs
my = y2 + 78
mw = 560
rect(ax + 30, my, mw, 62, *LZS, 10, None, 1.4)
img("aws-organizations", ax + 46, my + 15, 32)
text(ax + 90, my + 28, "org-management", 17, 600, INK, mono=True)
text(ax + 90, my + 49, "Organizations, Control Tower, SCPs and RCPs, billing", 14, 500, SUB)
COLS = [
    ("Security OU", 70, 300),
    ("Infrastructure OU", 390, 300),
    ("Other OUs", 710, 260),
    ("Workloads OU", 990, W - M - 30 - 990),
]
by = my + 62 + 34
oy = by + 30
pth(f"M{ax + 30 + mw / 2} {my + 66} V{by}", head=False)
pth(f"M{COLS[0][1] + COLS[0][2] / 2} {by} H{COLS[3][1] + 220}", head=False)
for name, x, w in COLS:
    cx = x + w / 2 if name != "Workloads OU" else x + 220
    line(cx, by, cx, oy - 6)
OH = 300
SEC = ["sec-log-archive", "sec-security-tooling", "sec-backup-admin", "sec-forensics", "sec-recovery"]
INF = ["infra-identity", "infra-network", "infra-shared-services", "infra-ai-platform", "infra-observability"]
for (name, x, w), accts in ((COLS[0], SEC), (COLS[1], INF)):
    rect(x, oy, w, OH, *LZS, 10, None, 1.4)
    img("aws-organizational-unit", x + 14, oy + 14, 28)
    text(x + 50, oy + 36, name, 20, 700)
    for i, a in enumerate(accts):
        acct(x + 14, oy + 58 + i * 46, w - 28, a)
name, x, w = COLS[2]
rect(x, oy, w, OH, *LZS, 10, None, 1.4)
img("aws-organizational-unit", x + 14, oy + 14, 28)
text(x + 50, oy + 36, name, 20, 700)
for i, n in enumerate(["Sandbox", "Policy Staging", "Exceptions", "Transitional", "Suspended"]):
    text(x + 22, oy + 84 + i * 44, n, 16, 500, SUB)
# workloads OU, the focal point
name, wx, ww = COLS[3]
wy = oy
rect(wx, wy, ww, OH, "#fff", TEAL, 10, None, 2.2)
img("aws-organizational-unit", wx + 14, wy + 14, 28)
text(wx + 50, wy + 36, name, 20, 700)
text(wx + 196, wy + 36, "one account per environment", 14, 500, SUB)
sy = wy + 60
nw = 450
rect(wx + 16, sy, nw, OH - 76, "#fff", BOR, 8, "5 4", 1.2)
text(wx + 30, sy + 26, "NonProd", 16, 700, TEAL)
cw2 = (nw - 28 - 12) / 2
acct(wx + 30, sy + 44, cw2, "amla-dev", True, "on merge")
acct(wx + 30 + cw2 + 12, sy + 44, cw2, "amla-test", True, "after dev")
text(wx + 30, sy + 204, "other teams' nonprod accounts", 14, 500, MUTE)
px = wx + 16 + nw + 16
pw = wx + ww - 16 - px
rect(px, sy, pw, OH - 76, "#fff", BOR, 8, "5 4", 1.2)
text(px + 14, sy + 26, "Prod", 16, 700, TEAL)
acct(px + 14, sy + 44, pw - 28, "amla-prod", True, "after approval")
text(px + 14, sy + 204, "other teams' prod accounts", 14, 500, MUTE)
for rx0 in (wx + 30, wx + 30 + cw2 + 12, px + 14):
    tag(rx0, sy + 120, "Sydney")
    tag(rx0, sy + 152, "Melbourne copies")

# inside each amla account: who manages what
iy = oy + OH + 56
iw = aw - 60
ih = 410
rect(ax + 30, iy, iw, ih, "#fff", TEAL, 12, None, 2.2)
img("aws-account", ax + 48, iy + 16, 30)
text(ax + 90, iy + 38, "Inside each amla account: who manages what", 22, 700)
text(ax + 90 + 520, iy + 38, "the app looks up what was vended by name and never changes it", 16, 500, SUB)
line(wx + ww / 2, wy + OH + 4, wx + ww / 2, iy - 6)
VEND = [
    ("aws-account", "Account and|budget"),
    ("aws-vpc", "Private VPC,|no internet route"),
    ("aws-iam-role", "Plan and|deploy roles"),
    ("aws-iam", "Permissions|boundary"),
    ("aws-s3", "State|bucket"),
    ("aws-kms", "KMS|key"),
    ("aws-bedrock", "Sonnet|inference profile"),
    ("aws-agentcore", "AgentCore Gateway|and Cedar engine"),
    ("aws-agentcore", "Case-scoped|session context"),
    ("aws-backup", "Backup|vault"),
]
BUILT = [
    ("aws-agentcore", "Six agents on|AgentCore Runtime"),
    ("aws-iam-role", "App roles inside|the boundary"),
    ("aws-lambda", "Nine read-only|tools"),
    ("aws-step-functions", "Workflow and|event intake"),
    ("aws-bedrock", "Haiku and Opus|inference profiles"),
    ("aws-bedrock", "Guardrails|and prompts"),
    ("aws-s3", "Knowledge base|on S3 Vectors"),
    ("aws-appconfig", "Flags and|kill switch"),
    ("aws-s3", "Audit record,|seven-year lock"),
    ("aws-ecr", "Signed images|and alarms"),
]
half = (iw - 40 - 20) / 2
hy = iy + 62
for hx, items, title, path, style in (
    (ax + 50, VEND, "Vended by the landing zone", "blueprints/ai-agent", LZS),
    (ax + 50 + half + 20, BUILT, "Built by the AML agents repo", "infra/ and app/", ("#fff", TEAL)),
):
    rect(hx, hy, half, ih - 80, *style, 10, None, 1.8)
    text(hx + 18, hy + 34, title, 20, 700, TEAL)
    text(hx + half - 18, hy + 34, path, 14, 400, MUTE, "end", mono=True)
    tw = (half - 36 - 4 * 10) / 5
    for i, (ic, t) in enumerate(items):
        tx = hx + 18 + (i % 5) * (tw + 10)
        ty = hy + 52 + (i // 5) * 136
        rect(tx, ty, tw, 124, "#fff", RULE, 8)
        img(ic, tx + tw / 2 - 20, ty + 12, 40)
        for j, tt in enumerate(t.split("|")):
            text(tx + tw / 2, ty + 80 + j * 19, tt, 15, 600, INK, "middle")

gy = iy + ih + 24
gh = 82
BXX = (M + 1060 + 30 + W - M) / 2
built_bottom = hy + ih - 80
h2 = gy + gh + 26 - y2
rect(ax, y2, aw, h2, AWSF, AWSB, 12, None, 1.6)
o.insert(AWS_AT, o.pop())
head(
    ax + 20,
    y2 + 44,
    "2",
    "AWS organisation",
    "AWS Control Tower (landing zone 4.0, pinned in code) and the SRA; Sydney, Melbourne and Singapore",
)
img("aws", ax + aw - 80, y2 + 18, 52)
text((xb[3] + xb[4] + CW) / 2 - 18, y2 + 44, "Azure and Google Cloud: equivalent foundations", 14, 500, MUTE, "end")
rect(ax + 30, gy, BXX - 40 - (ax + 30), gh, *LZS, 10, None, 1.6)
shield(ax + 48, gy + 18, 28)
text(ax + 90, gy + 28, "Landing zone guardrails across governed accounts", 17, 700)
text(
    ax + 90,
    gy + 50,
    "SCPs and RCPs: approved Bedrock models through VPC endpoints only (GR-13), logging protected against unauthorised changes (GR-06),",
    14,
    500,
    SUB,
)
text(ax + 90, gy + 70, "and no long-lived deployment credentials (GR-09).", 14, 500, SUB)

# app deploys: both deploy steps join, then one arrow into the Workloads OU
d4 = xb[3] + CW / 2
d5 = xb[4] + CW / 2
yj = rB + CH + 26
pth(
    f"M{d4} {rB + CH + 4} V{yj - 10} Q{d4} {yj} {d4 + 10} {yj} H{d5 - 10} Q{d5} {yj} {d5} {yj - 10} V{rB + CH + 4}",
    head=False,
)
mx = (d4 + d5) / 2
line(mx, yj, mx, wy - 6)
role_pill(mx - 12, yj + 16, "amla-<env>-deploy role")

# ---- 3 Enterprise and the bank
y3 = y2 + h2 + 70
h3 = 300
ew = 1010
rect(M, y3, ew, h3, PAPER, MUTE, 12, "6 6", 1.6)
head(M + 20, y3 + 42, "3", "Enterprise shared services", "run by the enterprise for every cloud")
ENT = [
    ("IDENTITY AND ACCESS", [("entra-id", "Identity", "Entra ID"), ("cyberark", "PAM, secrets", "CyberArk")]),
    (
        "DELIVERY",
        [
            ("servicenow", "ITSM", "ServiceNow"),
            ("github", "Source and CI", "GitHub"),
            ("jfrog", "Artifacts", "Artifactory"),
        ],
    ),
    (
        "SECURITY AND OPERATIONS",
        [("azure-sentinel", "SIEM", "Sentinel"), ("wiz", "CNAPP", "Wiz"), ("datadog", "Observability", "Datadog")],
    ),
]
ecw = groups(M + 20, y3 + 70, ew - 40, ENT)
bx = M + ew + 30
bw = W - M - bx
rect(bx, y3, bw, h3, PAPER, MUTE, 12, "6 6", 1.6)
head(bx + 20, y3 + 42, "4", "The bank", "on-premises, over Direct Connect")
BANK = [
    ("ALERTS", [("pulse", "Monitoring", "transaction alerts"), ("case", "Cases", "decisions")]),
    (
        "READ ONLY, THROUGH THE TOOLS",
        [
            ("bank", "Core banking", "transactions"),
            ("idcard", "KYC", "customer records"),
            ("search", "Screening", "name matches"),
        ],
    ),
]
groups(bx + 20, y3 + 70, bw - 40, BANK)
text(
    bx + 20, y3 + h3 - 18, "Analysts decide in case management and lodge SMRs in AUSTRAC Online by hand.", 14, 500, SUB
)
# connections up into AWS
ex = M + 20 + 5 * ecw + 3 * 10 + 2 * 26 + ecw / 2
line(ex, y3 - 6, ex, y2 + h2 + 6, dash="7 5", head=False)
label(ex - 12, y3 - 30, "enterprise integrations", "end")
bxx = bx + bw / 2
line(bxx, y3 - 6, bxx, built_bottom + 6, dash="7 5", head=False)
label(bxx + 12, y3 - 40, "authenticated event intake;")
label(bxx + 12, y3 - 20, "tool calls through the inspected hub")

H = y3 + h3 + 50
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", True)

desc = (
    "Where the AML agents sit in the bank, end to end. 1 Code and delivery: two repos and two teams. "
    "The landing-zones repo, owned by the platform team, takes a ServiceNow request with business approval, "
    "a pull request with requests/teams/amla.yaml and the tenants/amla folders vend.py generates from it, schema, OPA placement and Checkov checks, platform review, "
    "then the lz-deploy role plans and applies over OIDC, prod after a change record and approval. It hands over in each GitHub environment "
    "the account, VPC and subnets, plan and deploy roles and the permissions boundary. The aml-agents repo, owned by the AML "
    "agents team, takes a pull request, checks and evals, code owner review, then deploys dev and test on merge and prod after "
    "approval and a change record, with the amla-<env>-deploy role over OIDC. 2 AWS organisation: Control Tower and the Security Reference "
    "Architecture. The landing zone owns the Management, Security and Infrastructure OUs and their accounts, and in each amla-dev, "
    "amla-test and amla-prod account vends the account and budget, private VPC, plan and deploy roles, permissions boundary, state bucket, "
    "KMS key, inference profile, AgentCore Gateway with its Cedar policy engine, case-scoped session context and backup vault. The aml-agents repo "
    "builds the six agents, app roles inside the boundary, nine tools, the workflow, Haiku and Opus inference profiles and a guardrail per agent, prompts and knowledge, "
    "flags, the audit record, agent images and alarms. Logs go to sec-log-archive and traffic through infra-network. Landing zone guardrails "
    "apply across governed accounts. 3 Enterprise shared services, not deployed here: Entra ID, ServiceNow, GitHub, Sentinel as SIEM, Wiz as CNAPP, Datadog, Artifactory and CyberArk. "
    "4 The bank on-premises, reached over Direct Connect through the hub: transaction monitoring, case management, core banking, customer and KYC records and sanctions screening; analysts lodge SMRs in AUSTRAC Online by hand."
)
out = sys.argv[1] if len(sys.argv) > 1 else str(OUT)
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
fonts += f"@font-face{{font-family:'Geist Mono';font-weight:600;src:url(data:font/woff2;base64,{font('GeistMono-Regular.woff2')}) format('woff2');}}"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<title>AML agents: in the enterprise</title>
<desc>{e(desc)}</desc>
<defs><style>{fonts}</style>
<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{TEAL}"/></marker>
<marker id="as" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{TEAL}"/></marker></defs>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
{"".join(o)}
</svg>'''
pathlib.Path(out).write_text(svg)
print(out, W, H)
