#!/usr/bin/env python3
"""Draws docs/images/trust.svg, the trust boundaries.

usage: python3 scripts/diagrams/trust.py [out.svg], then scripts/diagrams/svg-for-github.py docs/images/trust.svg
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
P["warn"] = (
    '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>'
)
P["db"] = (
    '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>'
)
P["flag"] = '<path d="M4 22V4M4 4h13l-2 4 2 4H4"/>'


def control(x, y, w, lines):
    h = 32 if len(lines) == 1 else 52
    rect(x, y, w, h, TINT, TEAL, 16, None, 1.6)
    shield(x + 9, y + h / 2 - 10, 20)
    for j, ln in enumerate(lines):
        text(x + 36, y + 21 + j * 20, ln, 14, 600, TEAL)
    return h


def alert(x, y, w, label):
    rect(x, y, w, 32, AMB_F, AMB_S, 16, None, 1.2)
    nic("warn", x + 11, y + 7, 18, AMB_T)
    text(x + 36, y + 21, label, 14, 500, AMB_T)


def ic(k, x, y, s=24):
    if k == "shield":
        shield(x, y, s)
    elif k == "warn":
        nic(k, x, y, s, AMB_T)
    elif k.startswith("i:"):
        img(k[2:], x, y, s)
    else:
        nic(k, x, y, s)


def row(x, y, k, a, b=None):
    ic(k, x, y + 2, 24)
    text(x + 38, y + 17, a, 16, 600)
    for j, part in enumerate((b or "").split("|") if b else []):
        text(x + 38, y + 38 + j * 18, part, 14, 500, SUB)


def boxhead(x, y, w, k, t, hl=False):
    card(x, y, w, LH, hl=hl, stroke=None if hl else BOR)
    ic(k, x + 16, y + 15, 26)
    text(x + 52, y + 35, t, 18, 700)
    o.append(f'<line x1="{x + 16}" y1="{y + 56}" x2="{x + w - 16}" y2="{y + 56}" stroke="{RULE}"/>')


# header and legend
TITLE = "AML agents: trust boundaries and data"
text(M, 70, TITLE, 38, 700)
text(
    M,
    104,
    "Secure by design: prompt injection and data leakage. Bank records and model output are both untrusted, and each line is held outside the model.",
    17,
    500,
    SUB,
)
lx = 1330
ly = 50
control(lx, ly, 104, ["Control"])
alert(lx + 120, ly, 186, "Residual risk")
line(lx + 330, ly + 16, lx + 380, ly + 16)
text(lx + 390, ly + 21, "Flow", 14, 500, SUB)

# column headers
LW = 190
X0 = M + LW + 12
G = 16
CWS = [380, 440, 310]
CWS.append(W - M - 10 - X0 - sum(CWS) - 3 * G)
CX = [X0 + sum(CWS[:i]) + i * G for i in range(4)]
HY = 132
for i, (k, t) in enumerate(
    [
        ("case", "What crosses"),
        ("shield", "Controls at the line"),
        ("stop", "Restricts"),
        ("warn", "Residual risk"),
    ]
):
    fill, st = (AMB_F, AMB_S) if k == "warn" else ("#fff", BOR)
    rect(CX[i], HY, CWS[i], 52, fill, st, 8, None, 1.3)
    ic(k, CX[i] + 16, HY + 13, 26)
    text(CX[i] + 54, HY + 34, t, 20, 700, AMB_T if k == "warn" else INK)

lanes = [
    (
        ["Bank", "records"],
        ["Untrusted text", "from the bank's", "systems, one alert", "at a time"],
        (
            "Records for one alert",
            [
                ("case", "Payment references", "Anyone who pays a customer"),
                ("idcard", "Case and KYC notes", "Anyone who writes a note"),
                ("search", "Adverse media", "From screening sources"),
            ],
        ),
        (
            "Gateway and tools",
            [
                ["Run grant: one agent, one alert, one round"],
                ["Gateway: IAM caller and AgentCore Policy,", "enforced in prod"],
                ["Cedar check in the tools, outside the model"],
                ["Free text quoted as data, IDs masked"],
            ],
        ),
        (
            "Reach and actions",
            [
                "Reading outside the alert",
                "Leads no tool returned",
                "Tools an agent wasn't given",
                "Any save, close or lodge",
            ],
        ),
        (
            "plain",
            "Quoted text",
            [
                "Text inside the alert's own",
                "records reaches the agent,",
                "quoted, and flagged if it",
                "reads like an instruction.",
            ],
            None,
        ),
    ),
    (
        ["Model", "call"],
        ["Quoted records and", "the prompt into the", "model, one step at", "a time"],
        (
            "Prompt and tool results",
            [
                ("spec", "Numbered prompt version", "Reviewed in Git"),
                ("case", "Only the fields the step needs", "Records as quoted data"),
                ("archive", "No memory of other cases", "Context comes from the workflow"),
            ],
        ),
        (
            "Bedrock and the runtime",
            [
                ["Bedrock Guardrails: pinned version per", "agent, required by IAM"],
                ["No persistent agent memory, internet", "access, code interpreter or browser"],
                ["Step limit and token budget, per agent", "and per alert"],
            ],
        ),
        (
            "Known attacks and cost",
            [
                "Prompt attacks the filter",
                "catches",
                "Personal details in outputs",
                "Denied topics",
                "Unbounded token consumption",
                "and execution cost",
            ],
        ),
        (
            "amber",
            "Planted instructions",
            ["One that gets past the", "guardrail and the model."],
            "Can sway a recommendation",
        ),
    ),
    (
        ["Agent", "output"],
        ["Findings and the", "draft into the", "workflow. Model", "output is untrusted", "too"],
        (
            "Findings, leads, draft",
            [
                ("spec", "Findings", "Each cites its record"),
                ("search", "Leads", "Customers or accounts to read next"),
                ("decision", "Draft", "Recommends lodge, close or escalate"),
            ],
        ),
        (
            "Workflow and Checker code",
            [
                ["Schemas and limits on every answer"],
                ["Leads kept only if a tool returned them"],
                ["Source check on every cited value"],
                ["Checker code: facts, citations and", "sanctions or PEP list matches"],
            ],
        ),
        (
            "Made-up and missing facts",
            [
                "Made-up amounts and dates",
                "Omitted list matches",
                "Scope widened by free text",
                "Values the cited record lacks",
            ],
        ),
        (
            "amber",
            "Wrong conclusions",
            ["Drawn from true facts. Only", "the Checker's judgement and", "the analyst stand in the way."],
            "May pass code checks",
        ),
    ),
    (
        ["Analyst", "decision"],
        ["The package into", "the bank's case", "system, where a", "person decides"],
        (
            "Package for the analyst",
            [
                ("case", "Every finding", "Linked to its record"),
                ("warn", "Banners", "For anything not done or checked"),
                ("spec", "The draft and its hash", "What an approval must name"),
            ],
        ),
        (
            "Case system",
            [
                ["Approval bound to the alert, its", "assigned analyst and the draft hash"],
                ["Used once. Anything else is refused,", "audited and alarmed"],
                ["Kill switch withholds the draft and", "sends the alert to the manual path"],
            ],
        ),
        (
            "Misused approvals",
            [
                "Approval replay",
                "A decision by another analyst",
                "Approval of a different draft",
                "Agents closing or lodging",
            ],
        ),
        (
            "teal",
            "The analyst decides",
            [
                "Human review is the final",
                "decision gate.",
                "Lodging with AUSTRAC is",
                "done by hand.",
            ],
            None,
        ),
    ),
]
flows = ["quoted records", "model answers", "package"]

y = HY + 52 + 26
GAPL = 44
for k, (name, sub, cross, ctrl, stops, still) in enumerate(lanes):
    pills = ctrl[1]
    LH = max(72 + sum(32 if len(c) == 1 else 52 for c in pills) + 10 * (len(pills) - 1) + 16, 72 + 3 * 50 + 8)
    h = LH + 20
    rect(M, y, W - 2 * M, h, LANE, LANE, 10)
    rect(M + 10, y + 10, LW - 10, h - 20, TINT, TBOR, 8)
    circ(M + 41, y + 41, str(k + 1))
    for j, ln in enumerate(name):
        text(M + 26, y + 92 + j * 27, ln, 24, 700)
    for j, ln in enumerate(sub):
        text(M + 26, y + 147 + j * 21, ln, 15, 500, SUB)
    cy = y + 10
    # what crosses
    boxhead(CX[0], cy, CWS[0], "flag", cross[0])
    for j, (ik, a, b) in enumerate(cross[1]):
        row(CX[0] + 16, cy + 72 + j * 50, ik, a, b)
    if k:
        fx = CX[0] + CWS[0] / 2
        line(fx, cy - GAPL - 8, fx, cy - 4)
        text(fx + 14, cy - GAPL / 2 - 2, flows[k - 1], 14, 400, TEAL, mono=True)
    # controls
    boxhead(CX[1], cy, CWS[1], "shield", ctrl[0])
    py = cy + 72
    for c in pills:
        py += control(CX[1] + 16, py, CWS[1] - 32, c) + 10
    # stops
    boxhead(CX[2], cy, CWS[2], "stop", stops[0])
    sy = cy + 72
    for ln in stops[1]:
        cont = ln[0].islower()
        if not cont:
            nic("check", CX[2] + 16, sy + 2, 20)
        text(CX[2] + 46, sy + 17 - (8 if cont else 0), ln, 16, 600)
        sy += 22 if cont else 30
    # is a residual risk
    kind, t, ls, pill = still
    x3, w3 = CX[3], CWS[3]
    if kind == "teal":
        rect(x3, cy, w3, LH, TINT, TEAL, 8, None, 2.2)
        shield(x3 + 16, cy + 15, 26)
        text(x3 + 52, cy + 35, t, 18, 700)
        text(x3 + 52, cy + 57, "every alert", 18, 700)
        for j, ln in enumerate(ls):
            text(x3 + 16, cy + 98 + j * 21, ln, 16, 500, SUB)
    else:
        boxhead(x3, cy, w3, "warn" if kind == "amber" else "bot", t)
        for j, ln in enumerate(ls):
            text(x3 + 16, cy + 84 + j * 21, ln, 16, 500, SUB)
        if pill:
            alert(x3 + 16, cy + LH - 48, w3 - 32, pill)
    y += h + GAPL - 20 + (20 if k < 3 else 0)

# every model call
y5 = y + 6
LH = 160
h5 = LH + 20
rect(M, y5, W - 2 * M, h5, LANE, LANE, 10)
rect(M + 10, y5 + 10, LW - 10, h5 - 20, TINT, TBOR, 8)
shield(M + 26, y5 + 24, 32)
text(M + 26, y5 + 84, "Every", 24, 700)
text(M + 26, y5 + 111, "model call", 24, 700)
text(M + 26, y5 + 136, "three separate controls,", 14, 500, SUB)
text(M + 26, y5 + 154, "none implies another", 14, 500, SUB)
cards5 = [
    (
        "noweb",
        "Private network",
        [
            "No internet route. Bedrock and AgentCore only",
            "through VPC endpoints. Says nothing about",
            "which model or guardrail is used.",
        ],
        "→ see network image",
    ),
    (
        "key",
        "Model authorisation",
        [
            "The landing zone's SCP allows approved models;",
            "each agent role only its own inference profile.",
            "Says nothing about guardrails.",
        ],
        "→ see identity image",
    ),
    (
        "shield",
        "Mandatory Bedrock Guardrail",
        [
            "Each agent role may call a model only with its",
            "pinned guardrail version, by IAM condition key,",
            "so code in the container can't skip it.",
        ],
        None,
    ),
]
cw5 = (W - M - 10 - X0 - 2 * G) / 3
for i, (k, t, ls, ft) in enumerate(cards5):
    x = X0 + i * (cw5 + G)
    boxhead(x, y5 + 10, cw5, k, t)
    if ft:
        text(x + cw5 - 16, y5 + 45, ft, 14, 600, TEAL, "end")
    for j, ln in enumerate(ls):
        text(x + 16, y5 + 92 + j * 21, ln, 16, 500, SUB)

# customer data
y6 = y5 + h5 + 24
LH = 300
h6 = LH + 20
rect(M, y6, W - 2 * M, h6, LANE, LANE, 10)
rect(M + 10, y6 + 10, LW - 10, h6 - 20, TINT, TBOR, 8)
nic("db", M + 26, y6 + 24, 32)
text(M + 26, y6 + 92, "Customer", 24, 700)
text(M + 26, y6 + 119, "data", 24, 700)
for j, ln in enumerate(["What the agents", "read, where it", "stays and how long", "it's kept"]):
    text(M + 26, y6 + 147 + j * 21, ln, 15, 500, SUB)
cw6 = (W - M - 10 - X0 - 3 * G) / 4
dx = [X0 + i * (cw6 + G) for i in range(4)]
dy = y6 + 10
boxhead(dx[0], dy, cw6, "case", "What the agents read")
for j, (ik, a, b) in enumerate(
    [
        ("idcard", "Customer, KYC, transactions", "Restricted, read only, one alert"),
        ("case", "Alerts, findings, drafts", "Highest sensitivity: tipping-off"),
        ("search", "Sanctions, PEP and media", "From the screening systems"),
        ("book", "Policy and typology guides", "Knowledge base, no customer data"),
    ]
):
    row(dx[0] + 16, dy + 72 + j * 50, ik, a, b)
boxhead(dx[1], dy, cw6, "shield", "Where it stays")
py = dy + 72
for c in [
    ["Australian inference profile:", "Australian processing only"],
    ["Encrypted with bank-managed KMS keys"],
    ["Each step sees only what it needs"],
    ["Case outputs go only to the case system"],
]:
    py += control(dx[1] + 16, py, cw6 - 32, c) + 10
boxhead(dx[2], dy, cw6, "clock", "How long it's kept")
for j, (ik, a, b) in enumerate(
    [
        ("archive", "Audit record", "Seven years, immutable, masked"),
        ("spec", "Traces and logs", "90 days in prod, 30 in dev and test"),
        ("key", "Run grants", "Revoked after each step or|expire after 20 minutes"),
        ("bot", "Agent memory", "None. Nothing carries across cases"),
    ]
):
    row(dx[2] + 16, dy + 72 + j * 50 + (18 if j == 3 else 0), ik, a, b)
boxhead(dx[3], dy, cw6, "lock", "Excluded from model inputs", hl=True)
for j, (a, b) in enumerate(
    [
        ("Full card and account numbers", "Last four only, fields and free text"),
        ("Tax file, passport, licence numbers", "Removed from fields and free text"),
        ("Full dates of birth", "Never returned; matched in the tool"),
        ("Health or sensitive notes", "Notes marked sensitive are dropped"),
    ]
):
    row(dx[3] + 16, dy + 72 + j * 50, "lock", a, b)
y5 = y6
h5 = h6

H = y5 + h5 + 46
text(W - M, H - 18, "github.com/euginevd/aml-agents", 14, 400, TEAL, "end", mono=True)
svg = wrap(
    W,
    H,
    TITLE,
    "Trust boundaries in the AML agents. Bank records and model output are both untrusted, and each boundary is held by a control in code or IAM, not by the model. 1 Bank records: payment references, case and KYC notes and adverse media for one alert reach the tools through a run grant for one agent, one alert and one round, the Gateway's IAM caller check and AgentCore Policy (enforced in prod), and a Cedar check in the tools; free text is quoted as data and identifiers masked. This restricts reading outside the alert, leads no tool returned, tools an agent wasn't given, and any save, close or lodge. Text inside the alert's own records still reaches the agent, quoted and flagged. 2 Model call: Bedrock Guardrails with a pinned version per agent, required by IAM; no persistent agent memory, internet access, code interpreter or browser; a step limit and token budget per agent and per alert. A planted instruction that gets past the guardrail is a residual risk: it can still sway a recommendation. 3 Agent output is untrusted too: schemas and limits, leads kept only if a tool returned them, a source check on every cited value, and Checker code for facts, citations and sanctions or PEP list matches. A wrong conclusion drawn from true facts is a residual risk, so only the Checker's judgement and the analyst stand in the way. 4 Analyst decision: approval is bound to the alert, its assigned analyst and the draft hash, used once, and anything else is refused, audited and alarmed; the kill switch withholds the draft. The analyst decides every alert, human review is the final decision gate, and lodges with AUSTRAC by hand. Every model call has three separate controls: a private network, model authorisation and a mandatory Bedrock Guardrail; none implies another. Customer data: the agents read customer, KYC and transaction records, alerts, findings and drafts, screening results and policy guides for one alert; model calls use the Australian inference profile (Australian processing only), data is encrypted with bank-managed KMS keys, each step sees only what it needs and case outputs go only to the case system. The audit record is kept seven years, traces and logs 90 days in prod, run grants are revoked after each step or expire after 20 minutes and agents keep no memory. Full card and account numbers, tax file, passport and licence numbers, full dates of birth and notes marked sensitive are excluded from model inputs, in structured fields and free text.",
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
out = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "docs/images/trust.svg")
open(out, "w").write(svg)
