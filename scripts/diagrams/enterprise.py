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


def label(x, y, s, anchor="start"):
    text(x, y, s, 14, 500, TEAL, anchor, True)


# owner styles
LZS = (TINT, TBOR)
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
CW = (W - M - 20 - CX - (NC - 1) * G) / NC
CH = 74
rA = y1 + 70
rB = rA + CH + 120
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
    text(M + 74, y + 30, name, 18, 700)
    lines(M + 74, y + 50, sub, 14, 500, SUB, 17, mono=False)


def steps(y, items, style):
    xs = []
    for i, (ic, t, s, gt) in enumerate(items):
        x = CX + i * (CW + G)
        rect(x, y, CW, CH, *style, 10)
        img(ic, x + 14, y + 14, 30)
        text(x + 54, y + 30, t, 17, 600)
        lines(x + 54, y + 50, s, 14, 500, SUB, 17)
        if gt:
            shield(x + CW - 32, y + 10, 22)
        if i < len(items) - 1:
            line(x + CW + 4, y + CH / 2, x + CW + G - 6, y + CH / 2)
        xs.append(x)
    return xs


lanecard(rA, "github", "landing-zones", "platform team|request to account", LZS)
xa = steps(
    rA,
    [
        ("servicenow", "Request", "ServiceNow, business|approval", True),
        ("github", "Request and tenants", "amla.yaml; vend.py writes|tenants/amla in the PR", False),
        ("opa", "Policy checks", "schema, OPA placement,|Checkov on the plan", False),
        ("github", "Review and merge", "platform team", True),
        ("terraform", "Plan and apply", "lz-deploy role; prod after|change record and approval", True),
    ],
    LZS,
)
lanecard(rB, "github", "aml-agents", "AML agents team|code to running agents", APS)
xb = steps(
    rB,
    [
        ("github", "Pull request", "app, infra, prompts,|flags, knowledge", False),
        ("github-actions", "Checks and evals", "just check, test, eval;|landing zone's Checkov", False),
        ("github", "Review and merge", "code owners: compliance,|model owners, security", True),
        ("github-actions", "Deploy dev, then test", "amla-<env>-deploy role,|on merge", False),
        ("terraform", "Deploy prod", "after approval and|a change record", True),
    ],
    APS,
)
# hand-over bar from Vend to the two deploy steps
vx = xa[4] + CW / 2
dx = xb[3] + CW / 2
G0 = rA + CH
yh = G0 + 62
line(vx, G0 + 4, vx, rB - 6)
pth(f"M{vx} {yh} H{dx + 10} Q{dx} {yh} {dx} {yh + 10} V{rB - 6}")
label(dx - 14, G0 + 84, "hands over in each GitHub environment:", "end")
label(dx - 14, G0 + 104, "account, VPC and subnets, amla-<env> plan and deploy roles, boundary", "end")
# landing zone apply leaves Vend and drops past the left of the app lane
lzx = CX - 10
yl = G0 + 30
pth(f"M{vx} {yl} H{lzx + 10} Q{lzx} {yl} {lzx} {yl + 10} V{y1 + h1 + 64}")
label(CX + 10, yl - 8, "platform pipeline, lz-deploy role: platform layers and the amla tenant")

# ---- 2 AWS organisation
y2 = y1 + h1 + 70
ax = M
aw = W - 2 * M
# column split
LX = ax + 30
LWc = 700
RX = LX + LWc + 70
RW = ax + aw - 30 - RX
top2 = y2 + 110

# platform OUs (left)
AWS_AT = len(o)
ous = [
    (
        "Management",
        "aws-organizations",
        [
            ("org-management", "Organizations, Control Tower, SCPs and RCPs, billing"),
        ],
    ),
    (
        "Security OU",
        "aws-organizational-unit",
        [
            ("sec-log-archive", "CloudTrail, Config, flow logs, Security Lake"),
            ("sec-security-tooling", "Security Hub, GuardDuty, Inspector"),
            ("sec-backup-admin, sec-forensics, sec-recovery", "central backup and clean recovery"),
        ],
    ),
    (
        "Infrastructure OU",
        "aws-organizational-unit",
        [
            ("infra-identity", "IAM Identity Center with Entra ID"),
            ("infra-network", "Cloud WAN, Network Firewall, Direct Connect, shared endpoints"),
            ("infra-ai-platform", "approved models, Bedrock Guardrails"),
            ("infra-shared-services, infra-observability", "CI runners, private CA, dashboards"),
        ],
    ),
    (
        "Other OUs",
        "aws-organizational-unit",
        [
            ("Sandbox, Policy Staging, Exceptions", "plus Transitional and Suspended"),
        ],
    ),
]
RH = 44
oy = top2
ou_y = {}
for name, ic, accts in ous:
    hgt = 56 + len(accts) * RH + 8
    rect(LX, oy, LWc, hgt, *LZS, 10)
    img(ic, LX + 16, oy + 14, 30)
    text(LX + 56, oy + 36, name, 20, 700)
    ry = oy + 56
    for a, s in accts:
        if a:
            text(LX + 56, ry + 18, a, 15, 600, INK, mono=True)
        text(LX + 56, ry + (36 if a else 18), s, 14, 500, SUB)
        if a:
            ou_y[a] = ry + 12
        ry += RH
    oy += hgt + 22
left_bottom = oy - 22

# workloads OU (right)
wy = top2
VEND = [
    ("aws-account", "Account and budget", "in Workloads OU, budget alerts"),
    ("aws-vpc", "Private VPC", "a /22, no internet, Cloud WAN"),
    ("aws-iam-role", "Plan and deploy roles", "trust only the amla repo"),
    ("aws-iam", "Permissions boundary", "amla-<env>-boundary"),
    ("aws-s3", "State bucket", "one Terraform state per env"),
    ("aws-kms", "KMS key", "data at rest"),
    ("aws-bedrock", "Inference profile", "Sonnet, Australian processing"),
    ("aws-agentcore", "AgentCore Gateway", "with its Cedar policy engine"),
    ("aws-agentcore", "Short-term memory", "case-scoped, no persistent agent memory"),
    ("aws-backup", "Backup vault", "local copies, tier important"),
]
BUILT = [
    ("aws-agentcore", "Six agents", "AgentCore Runtime, own identity"),
    ("aws-iam-role", "App roles", "app-role module, in the boundary"),
    ("aws-lambda", "Nine tools", "read-only targets on the Gateway"),
    ("aws-step-functions", "Workflow", "EventBridge intake, step Lambdas"),
    ("aws-bedrock", "Haiku and Opus inference profiles", "own profiles; a guardrail per agent"),
    ("aws-s3", "Prompts and knowledge", "numbered prompts, S3 Vectors"),
    ("aws-appconfig", "Flags", "kill switch per agent"),
    ("aws-s3", "Audit record", "seven-year object lock"),
    ("aws-ecr", "Agent images", "signed, scanned, replicated to Melbourne"),
    ("aws-cloudwatch", "Alarms", "dashboard, SMR deadline"),
]
IR = 58
inner_h = 120 + 66 + len(VEND) * IR + 16
rect(RX, wy, RW, inner_h, "#fff", BOR, 10, None, 1.6)
img("aws-organizational-unit", RX + 16, wy + 14, 30)
text(RX + 56, wy + 36, "Workloads OU", 20, 700)
text(RX + 210, wy + 36, "amla-dev and amla-test in NonProd, amla-prod in Prod", 16, 500, SUB)
text(
    RX + 56,
    wy + 64,
    "One account per environment, built in Sydney with copies in Melbourne, one Terraform state each.",
    14,
    500,
    SUB,
)
text(RX + 56, wy + 84, "The app looks up what was vended by name and never changes it.", 14, 500, SUB)
hw = (RW - 48 - 20) / 2
cx1 = RX + 24
cx2 = cx1 + hw + 20
cy = wy + 104
rect(cx1, cy, hw, 66 + len(VEND) * IR, *LZS, 10)
rect(cx2, cy, hw, 66 + len(BUILT) * IR, *APS, 10)
text(cx1 + 18, cy + 32, "VENDED BY THE LANDING ZONE", 14, 600, TEAL, mono=True)
text(cx1 + 18, cy + 52, "blueprints/ai-agent, via tenants/amla", 14, 400, MUTE, mono=True)
text(cx2 + 18, cy + 32, "BUILT BY THE AML AGENTS REPO", 14, 600, TEAL, mono=True)
text(cx2 + 18, cy + 52, "infra/, app/, prompts, flags, knowledge", 14, 400, MUTE, mono=True)
for col, items in ((cx1, VEND), (cx2, BUILT)):
    for i, (ic, t, s) in enumerate(items):
        yy = cy + 66 + i * IR
        if i:
            line(col + 16, yy, col + hw - 16, yy, head=False, sw=1, c=RULE)
        img(ic, col + 18, yy + 13, 30)
        text(col + 60, yy + 26, t, 16, 600)
        text(col + 60, yy + 45, s, 14, 500, SUB)
right_bottom = wy + inner_h

body_bottom = max(left_bottom, right_bottom)
gy = body_bottom + 56
gh = 64
h2 = gy + gh + 26 - y2
rect(ax, y2, aw, h2, AWSF, AWSB, 12, None, 1.6)
o.insert(AWS_AT, o.pop())
img("aws", ax + 24, y2 + 22, 48)
text(ax + 86, y2 + 48, "AWS organisation", 24, 700)
circ(ax + aw - 40, y2 + 40, "2")
text(
    ax + 86,
    y2 + 74,
    "AWS Control Tower (landing zone 4.0, pinned in code) and the Security Reference Architecture. Azure and Google Cloud implement equivalent cloud-native foundations.",
    14,
    500,
    SUB,
)
# guardrail band
rect(LX, gy, aw - 60, gh, *LZS, 10, None, 1.6)
shield(LX + 18, gy + 18, 28)
text(LX + 60, gy + 28, "Landing zone guardrails across governed accounts", 17, 700)
text(
    LX + 60,
    gy + 50,
    "SCPs and RCPs: approved Bedrock models through VPC endpoints only (GR-13), logging protected against unauthorised changes (GR-06), no long-lived deployment credentials (GR-09).",
    14,
    500,
    SUB,
)
for xx in (LX + LWc / 2, cx1 + hw / 2, cx2 + hw / 2):
    yb = left_bottom if xx < RX else right_bottom
    line(xx, gy - 4, xx, yb + 8, dash="1.5 6", sw=3.2)

# account card to platform accounts (short arrows across the gap)
for acct, lab in (("sec-log-archive", "logs"), ("infra-network", "network")):
    yy = ou_y[acct]
    line(RX - 4, yy, LX + LWc + 6, yy)
    label(LX + LWc + 35, yy - 10, lab, "middle")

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
label(mx - 12, yj + 34, "app pipeline, amla-<env>-deploy role: infra/ and agent images", "end")
label(lzx + 12, y1 + h1 + 34, "lz-deploy: platform accounts and the vended layer")

# ---- 3 Enterprise and the bank
y3 = y2 + h2 + 70
h3 = 250
ew = 1040
rect(M, y3, ew, h3, PAPER, MUTE, 12, "6 6", 1.6)
head(M + 20, y3 + 42, "3", "Enterprise shared services", "run by the enterprise for every cloud")
ent = [
    ("entra-id", "Entra ID", "sign-in, PIM, groups"),
    ("servicenow", "ServiceNow", "requests and changes"),
    ("github", "GitHub", "repos, Actions, OIDC"),
    ("azure-sentinel", "Sentinel", "SIEM"),
    ("wiz", "Wiz", "cloud posture"),
    ("datadog", "Datadog", "observability"),
]
ecw = (ew - 40 - 5 * 14) / 6
for i, (ic, t, s) in enumerate(ent):
    x = M + 20 + i * (ecw + 14)
    rect(x, y3 + 72, ecw, 150, "#fff", RULE, 10)
    img(ic, x + ecw / 2 - 20, y3 + 92, 40)
    text(x + ecw / 2, y3 + 162, t, 16, 600, INK, "middle")
    text(x + ecw / 2, y3 + 184, s, 14, 500, SUB, "middle")
bx = M + ew + 30
bw = W - M - bx
rect(bx, y3, bw, h3, PAPER, MUTE, 12, "6 6", 1.6)
head(bx + 20, y3 + 42, "4", "The bank", "")
text(bx + 200, y3 + 42, "on-premises, over Direct Connect", 16, 500, SUB)
bank = [
    ("data-centre", "Case system", "alerts, analyst decisions"),
    ("data-centre", "Core banking, KYC", "accounts, customers"),
    ("data-centre", "Screening", "sanctions, PEP, media"),
]
bcw = (bw - 40 - 2 * 14) / 3
for i, (ic, t, s) in enumerate(bank):
    x = bx + 20 + i * (bcw + 14)
    rect(x, y3 + 72, bcw, 150, "#fff", RULE, 10)
    img(ic, x + bcw / 2 - 20, y3 + 92, 40)
    text(x + bcw / 2, y3 + 162, t, 16, 600, INK, "middle")
    text(x + bcw / 2, y3 + 184, s, 14, 500, SUB, "middle")
# connections up into AWS
ex = M + 20 + 3 * (ecw + 14) + ecw / 2
line(ex, y3 - 6, ex, y2 + h2 + 6, dash="7 5", head=False)
label(ex + 12, y3 - 30, "reads logs and findings")
bxx = bx + bw / 2
line(bxx, y3 - 6, bxx, y2 + h2 + 6, dash="7 5", head=False)
label(bxx - 12, y3 - 30, "authenticated event intake; tool calls through the inspected hub", "end")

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
    "KMS key, inference profile, AgentCore Gateway with its Cedar policy engine, case-scoped short-term memory and backup vault. The aml-agents repo "
    "builds the six agents, app roles inside the boundary, nine tools, the workflow, Haiku and Opus inference profiles and a guardrail per agent, prompts and knowledge, "
    "flags, the audit record, agent images and alarms. Logs go to sec-log-archive and traffic through infra-network. Landing zone guardrails "
    "apply across governed accounts. 3 Enterprise shared services, not deployed here: Entra ID, ServiceNow, GitHub, Sentinel, Wiz and Datadog. "
    "4 The bank on-premises: the case system, core banking and KYC, and screening, reached over Direct Connect through the hub."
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
