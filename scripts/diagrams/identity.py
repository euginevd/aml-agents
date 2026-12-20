#!/usr/bin/env python3
"""Draws docs/images/identity.svg: how people, pipelines, agents and tool calls get identity and permissions.

usage: python3 scripts/diagrams/identity.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/identity.svg
Style and sources: scripts/diagrams/README.md. Fonts are Geist (SIL OFL 1.1). Helpers as in overview.py.
Facts come from infra/agents.tf, infra/roles.tf, infra/grants.tf, infra/gateway-policies.json, policies/cedar/,
app/workflow (run grants and the decision check), app/tools (grant lookup, X-On-Behalf-Of), .github/workflows,
CODEOWNERS, docs/spec/dependencies.md (what the landing zone vends) and decisions 0049, 0067, 0073, 0076 and 0080.
The platform side (Entra ID federation, PIM, emergency access) is the landing-zones identity image.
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
BOR = "#BFCAC6"
SUB = "#3F4A47"
TINT = "#EEF5F5"
TBOR = "#B9D6D8"
LANE = "#ECF0EE"
AMB_F = "#FBF1E1"
AMB_S = "#E2B66C"
AMB_T = "#7A5410"
W = 1800
M = 40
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
    "people": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14.5a5 5 0 0 1 5 5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="2"/><path d="M12 8V4M9 4h6M2 14h2M20 14h2"/><circle cx="9" cy="14" r="1"/><circle cx="15" cy="14" r="1"/>',
    "key": '<circle cx="8" cy="14" r="4"/><path d="m11 11 9-9M17 5l2 2M15 7l2 2"/>',
    "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15.5" r="1.4"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "check": '<path d="M9 11l3 3 8-8"/><path d="M20 12v6a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h9"/>',
    "case": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h10M7 17h6"/>',
    "bank": '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',
    "spec": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M8 13h8M8 17h5"/>',
    "stop": '<path d="M8 2h8l6 6v8l-6 6H8l-6-6V8z"/><path d="M8 12h8"/>',
    "box": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 12h8"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8"/>',
    "ticket": '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v3a2 2 0 0 0 0 4v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-3a2 2 0 0 0 0-4z"/><path d="M14 5v14" stroke-dasharray="2 2"/>',
    "nowrite": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/><path d="M3 3l18 18"/>',
}


def nic(k, x, y, s=26, c=TEAL):
    sc = s / 24
    o.append(
        f'<g transform="translate({x},{y}) scale({sc})" fill="none" stroke="{c}" stroke-width="{1.6 / sc if sc > 1 else 1.6}" stroke-linecap="round" stroke-linejoin="round">{P[k]}</g>'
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
    ls = label.split("\n")
    rect(x, y, w, 32 + 20 * (len(ls) - 1), TINT, TEAL, 16, None, 1.6)
    shield(x + 9, y + 6, 20)
    for j, s in enumerate(ls):
        text(x + 36, y + 21 + j * 20, s, 14, 600, TEAL)


def ph(label):
    return 32 + 20 * label.count("\n")


def alert(x, y, w, label):
    rect(x, y, w, 32, AMB_F, AMB_S, 16, None, 1.2)
    o.append(
        f'<g transform="translate({x + 10},{y + 7}) scale(.75)" fill="none" stroke="{AMB_T}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/></g>'
    )
    text(x + 36, y + 21, label, 14, 500, AMB_T)


def rp(pts, r=10):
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


def seg(d, dash=None, head=True, sw=2.4, c=TEAL):
    if isinstance(d, list):
        d = rp(d)
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    me = ' marker-end="url(#ah)"' if head else ""
    o.append(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{ds}{me}/>'
    )


def wrap(w, h, title, desc):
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
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{e(title)}</title>
<desc>{e(desc)}</desc>
<defs><style>{fonts}</style><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{TEAL}"/></marker></defs>
<rect width="{w}" height="{h}" fill="{PAPER}"/>
{"".join(o)}
</svg>'''


def ic(k, x, y, s):
    """An official icon (i:name) or a teal outline icon."""
    if k.startswith("i:"):
        img(k[2:], x, y, s)
    else:
        nic(k, x + 1, y + 1, s - 2)


# ---- the diagram ----
TITLE = "AML agents: identity and access"
text(M, 70, TITLE, 38, 700)
text(
    M,
    104,
    "Secure by design: least-privilege agents. One analyst per run, an identity per agent, a run grant authorising each tool call, issued per agent and round. No long-lived deployment or agent credentials.",
    17,
    500,
    SUB,
)
lx = W - M - 640
ly = 62
gate(lx, ly - 21, 104, "Control")
alert(lx + 118, ly - 21, 156, "Alert on denial")
seg([(lx + 292, ly - 5), (lx + 336, ly - 5)])
text(lx + 346, ly, "Identity and authentication", 15, 500, SUB)

LX = M + 14  # lane card
LW = 176
IX = LX + LW + 16  # intro card
IW = 330
CX = IX + IW + 52  # three right-hand cards
CG = 40
CW = (W - M - 14 - CX - 2 * CG) / 3


def lane(y, h, k, name, sub):
    rect(M, y, W - 2 * M, h, LANE, LANE, 12)
    rect(LX, y + 14, LW, h - 28, TINT, TBOR, 10, None, 1.2)
    ic(k, LX + 16, y + 32, 40)
    text(LX + 16, y + 106, name, 24, 700)
    for j, s in enumerate(sub):
        text(LX + 16, y + 132 + j * 20, s, 14, 500, SUB)


def intro(y, h, n, title, k, body, pills, pointer=None):
    rect(IX, y + 14, IW, h - 28, "#fff", BOR, 8, None, 1.3)
    circ(IX + 30, y + 44, n)
    text(IX + 56, y + 50, title, 18, 700)
    ic(k, IX + IW - 42, y + 30, 28)
    for j, s in enumerate(body):
        text(IX + 20, y + 86 + j * 22, s, 16, 500, INK if j == 0 else SUB)
    py = y + h - 28 - 16 - sum(ph(s) for _, s in pills) - 8 * (len(pills) - 1)
    if pointer:
        text(IX + 20, py - 14, pointer, 14, 600, TEAL)
    for j, (kind, s) in enumerate(pills):
        (gate if kind == "g" else alert)(IX + 16, py + j * 40, IW - 32, s)


def card(x, y, w, h, k, title, items, pill):
    rect(x, y, w, h, "#fff", BOR, 8, None, 1.3)
    ic(k, x + 16, y + 14, 30)
    text(x + 56, y + 36, title, 18, 700)
    for j, (ik, t, s) in enumerate(items):
        iy = y + 64 + j * 50
        ic(ik, x + 18, iy, 24)
        text(x + 54, iy + 13, t, 16, 600, INK)
        text(x + 54, iy + 33, s, 14, 500, SUB)
    kind, s = pill
    (gate if kind == "g" else alert)(x + 14, y + h - 14 - ph(s), w - 28, s)


def bus(y, label, from_y):
    """One teal bar from the intro card feeding the three cards below it with short straight arrows."""
    by = y + 22
    x0 = IX + IW
    mids = [CX + i * (CW + CG) + CW / 2 for i in range(3)]
    seg([(x0, from_y), (x0 + 26, from_y), (x0 + 26, by), (mids[-1], by)], head=False)
    for mx in mids:
        seg([(mx, by), (mx, y + 52)])
    text(x0 + 40, by - 8, label, 14, 400, TEAL, mono=True)


LH = 350
CH = LH - 66
y = 132
lanes = []

# 1 People
lane(
    y, LH, "i:entra-id", "People", ["Each run belongs to", "the assigned analyst;", "changes go through", "code owners"]
)
intro(
    y,
    LH,
    "1",
    "Identity: Entra ID",
    "i:entra-id",
    [
        "The bank's Entra ID signs in",
        "analysts to the case system and",
        "the team to AWS. Sign-in, PIM and",
        "emergency access are the platform's.",
    ],
    [("g", "Analyst identity on every run")],
    "→ landing-zones identity image",
)
bus(y, "Entra ID identity", y + 66)
cy = y + 52
card(
    CX,
    cy,
    CW,
    CH,
    "user",
    "Analyst",
    [
        ("case", "Case system sign-in", "the bank's own system, through Entra ID"),
        ("i:aws-eventbridge", "alert.assigned event", "starts the run, carries the analyst"),
        ("check", "Decision checked in code", "same analyst, names the exact draft"),
    ],
    ("g", "Only the assigned analyst decides"),
)
card(
    CX + CW + CG,
    cy,
    CW,
    CH,
    "i:aws-iam-identity-center",
    "Team in AWS",
    [
        ("i:aws-iam-identity-center", "IAM Identity Center", "Entra read-only group, vended per account"),
        ("eye", "Read-only in test and prod", "change by pull request and pipeline"),
        ("key", "Emergency change", "the landing zone's break-glass"),
    ],
    ("g", "Read-only, break-glass to change"),
)
card(
    CX + 2 * (CW + CG),
    cy,
    CW,
    CH,
    "i:github",
    "Code owners",
    [
        ("spec", "Prompts, evals, agent settings", "@bank/aml-model-owners"),
        ("search", "Knowledge, SMR format, flags", "@bank/aml-compliance"),
        ("lock", "Tool rules; infra and pipeline", "@bank/security; @bank/platform"),
    ],
    ("g", "Approve changes by path"),
)

# 2 Pipelines
y += LH + 20
lane(y, LH, "i:github-actions", "Pipelines", ["Keyless deploy", "through GitHub OIDC"])
intro(
    y,
    LH,
    "2",
    "CI/CD: GitHub Actions",
    "i:github",
    [
        "Authorised jobs request short-lived",
        "OIDC tokens. Vended roles trust",
        "only this repo; a GitHub",
        "environment per account.",
    ],
    [("g", "No long-lived deployment credentials")],
)
bus(y, "GitHub OIDC", y + 66)
cy = y + 52
card(
    CX,
    cy,
    CW,
    CH,
    "i:aws-iam-role",
    "Plan role",
    [
        ("spec", "Pull requests", "plans the first environment"),
        ("eye", "Read-only", "can't change the account"),
        ("check", "Any branch of this repo", "token claims checked by the role"),
    ],
    ("g", "Trusts only this repo"),
)
card(
    CX + CW + CG,
    cy,
    CW,
    CH,
    "i:aws-iam-role",
    "Deploy role",
    [
        ("i:github-actions", "Push to main", "deploys dev, then test"),
        ("check", "Prod environment", "required reviewers approve the deploy"),
        ("stop", "Kill switch workflow", "run by hand, with a reason recorded"),
    ],
    ("g", "Main and named environments only"),
)
card(
    CX + 2 * (CW + CG),
    cy,
    CW,
    CH,
    "i:aws-iam-role",
    "Roles it can make",
    [
        ("box", "Through app-role", "landing zone module, pinned to a commit"),
        ("lock", "amla-<env>-boundary", "the most any role here may do"),
        ("check", "check_roles.py", "refuses raw roles, admin policies, * on *"),
    ],
    ("g", "Permissions boundary enforced by IAM"),
)

# 3 AI agents
y += LH + 20
lane(y, LH, "bot", "AI agents", ["Six agents, each", "its own identity", "and role"])
intro(
    y,
    LH,
    "3",
    "Agent identity",
    "i:aws-agentcore",
    [
        "Each agent runs on AgentCore",
        "Runtime as its own workload",
        "identity and IAM role, made here",
        "inside the vended boundary.",
    ],
    [("g", "CloudTrail records the agent's\nIAM identity")],
)
bus(y, "Workload identity", y + 66)
cy = y + 52
card(
    CX,
    cy,
    CW,
    CH,
    "i:aws-agentcore",
    "Workload identity",
    [
        ("i:aws-agentcore", "amla-<env>-<agent>", "AgentCore Identity, one per agent"),
        ("bot", "Named to its runtime", "the six agents never share one"),
        ("key", "No token vault", "no outbound call needs a stored credential"),
    ],
    ("g", "No long-lived credentials"),
)
card(
    CX + CW + CG,
    cy,
    CW,
    CH,
    "i:aws-iam-role",
    "Agent role",
    [
        ("i:aws-iam-role", "amla-<env>-agent-<agent>", "trusted by AgentCore in this account"),
        ("i:aws-bedrock", "Own model profile", "only with its pinned guardrail version"),
        ("lock", "Own image, prompt and logs", "and decrypt with the account's key"),
    ],
    ("g", "Model calls only with its own guardrail"),
)
card(
    CX + 2 * (CW + CG),
    cy,
    CW,
    CH,
    "i:aws-iam-role",
    "The app's other roles",
    [
        ("i:aws-step-functions", "Workflow, steps, intake", "Step Functions, Lambda, EventBridge"),
        ("i:aws-lambda", "Tools and deadline watch", "Lambda, one role each"),
        ("i:aws-s3", "Knowledge, replication, logs", "Bedrock, S3, Firehose, CloudWatch Logs"),
    ],
    ("g", "Each trusted only by its own service"),
)

# 4 Tool calls, a real path: grant, Gateway, tools Lambda, bank systems
y += LH + 20
lane(y, LH, "key", "Tool calls", ["On behalf of the", "analyst, scoped", "to one alert"])
intro(
    y,
    LH,
    "4",
    "Run grant",
    "i:aws-dynamodb",
    [
        "The workflow writes one per agent",
        "per round: alert, analyst, trace,",
        "in-scope customers and accounts.",
        "Revoked when the step ends,",
        "or expires after 20 minutes.",
    ],
    [("g", "Grant ID added outside the model")],
)
cy = y + 52
mid = cy + CH / 2
xs = [CX + i * (CW + CG) for i in range(3)]
seg([(IX + IW, mid), (xs[0] - 4, mid)])
text(IX + IW + 6, mid - 10, "grant", 14, 400, TEAL, mono=True)
for i in range(2):
    seg([(xs[i] + CW, mid), (xs[i + 1] - 4, mid)])
card(
    xs[0],
    cy,
    CW,
    CH,
    "i:aws-agentcore",
    "AgentCore Gateway",
    [
        ("i:aws-iam-role", "Signed with the agent's role", "IAM authentication"),
        ("i:aws-agentcore", "AgentCore Policy, Cedar", "one permit per agent, its own tools"),
        ("ticket", "Run grant required", "nothing else is permitted"),
    ],
    ("g", "Triage, Drafter and Checker have\nno tool access"),
)
card(
    xs[1],
    cy,
    CW,
    CH,
    "i:aws-lambda",
    "Tools Lambda",
    [
        ("i:aws-dynamodb", "Looks up the grant", "builds the scope; ignores the model's"),
        ("lock", "Cedar in policies/cedar", "agent, tool, scope and analyst"),
        ("nowrite", "Agents cannot modify bank records", "saving and closing are the workflow's"),
    ],
    ("a", "No live grant: refused, alarm raised"),
)
card(
    xs[2],
    cy,
    CW,
    CH,
    "bank",
    "Bank systems",
    [
        ("i:entra-id", "X-On-Behalf-Of: analyst context", "not proof of identity or authorisation"),
        ("eye", "Read-only", "customer, accounts, screening"),
        ("user", "Access restricted", "to the analyst's authorised scope"),
    ],
    ("g", "Agent, analyst and trace on every call"),
)

H = y + LH + 52
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)
svg = wrap(
    W,
    H,
    TITLE,
    "How people, pipelines, agents and tool calls get identity and permissions in the vended AWS accounts. "
    "1 People: the bank's Entra ID signs analysts in to the case system and the team in to AWS. The alert.assigned "
    "event carries the assigned analyst, and the decision is checked in code: same analyst, exact draft. The team "
    "gets the Entra read-only group through IAM Identity Center, read-only in test and prod with the landing zone's "
    "break-glass to change. Code owners approve changes by path. Sign-in, PIM and emergency access are in the "
    "landing zone. 2 Pipelines: Authorised GitHub Actions jobs request short-lived OIDC tokens. The read-only plan role "
    "trusts any branch of this repo and plans pull requests; the deploy role trusts main and named environments, "
    "deploys dev then test, prod after required reviewers, and runs the kill switch. Every role is made through the "
    "landing zone's app-role module inside amla-<env>-boundary, checked by check_roles.py and enforced at apply. "
    "No long-lived deployment credentials. 3 AI agents: each of the six agents has its own AgentCore workload "
    "identity and IAM role, trusted by AgentCore in this account, calling only its own model profile with its "
    "pinned guardrail. No token vault. The app's other roles are each trusted only by their own AWS service. "
    "4 Tool calls: the workflow writes a run grant per agent per round with the alert, analyst, trace and in-scope "
    "parties, revoked when the step ends or expiring after 20 minutes. The harness adds its ID outside the model. AgentCore Gateway checks the "
    "agent's role and AgentCore Policy in Cedar; the tools Lambda looks up the grant and checks Cedar again; bank "
    "systems are read with the analyst's context in X-On-Behalf-Of, not proof of identity or authorisation. A call with no live grant is refused and raises an alarm.",
)
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "docs/images/identity.svg")
open(out, "w").write(svg)
