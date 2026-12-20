#!/usr/bin/env python3
"""Draws docs/images/social.png, the GitHub social preview (1280 x 640).

usage: python3 scripts/diagrams/social.py [out.png]. Needs the Playwright CLI (npm i -g playwright, then playwright install chromium).
The landing-zones and aml-agents previews share this template; only CONTENT differs. Upload the PNG under Settings, Social preview.
"""

import base64
import pathlib
import subprocess
import sys
import tempfile
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent

CONTENT = {
    "repo": "aml-agents",
    "current": "aml",
    "eyebrow": "Agents investigate. Code enforces. Analysts decide.",
    "title": ["Secure agentic AI", "for AML"],
    "line": "AI agents investigate alerts, gather evidence and draft suspicious matter reports. Analysts retain decision authority.",
    "tiles": [("aws", "AWS"), ("aws-agentcore", "Bedrock AgentCore"), ("aws-step-functions", "Step Functions")],
}


def b64(path: pathlib.Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def font(name: str, weight: int) -> str:
    family = "GeistMono" if "Mono" in name else "Geist"
    return f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{b64(HERE / 'fonts' / name)});font-weight:{weight}}}"


SHIELD = (
    '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#0B6B74" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/>'
    '<path d="M9 12l2 2 4-4"/></svg>'
)

CSS = """
*{margin:0;box-sizing:border-box}
body{width:1280px;height:640px;background:#F6F7F5;font-family:Geist;color:#111716;position:relative;overflow:hidden}
.left{position:absolute;left:96px;top:88px;width:720px;display:flex;flex-direction:column;gap:18px}
.eyebrow{display:flex;gap:10px;align-items:center;font:20px GeistMono;color:#0B6B74;letter-spacing:.06em;text-transform:uppercase}
h1{font-size:66px;line-height:1.04;font-weight:700;letter-spacing:-.02em}
p{width:745px;font-size:26px;line-height:1.35;color:#3F4A47}
.tiles{position:absolute;right:96px;top:148px;width:330px;background:#fff;border:1.5px solid #BFCAC5;border-radius:18px;padding:20px 24px}
.tile{display:flex;align-items:center;gap:16px;height:70px;font-size:22px;font-weight:600}
.tile+.tile{border-top:1px solid #D3DBD7}
.tile img{width:44px;height:44px;object-fit:contain}
.set{position:absolute;left:96px;bottom:118px;display:flex;align-items:center;font-size:20px;font-weight:600}
.chip{padding:12px 20px;border-radius:999px;border:2px solid #0B6B74;color:#0B6B74;background:#fff}
.chip.on{background:#0B6B74;color:#fff}
.arrow{display:flex;align-items:center;font:16px GeistMono;color:#0B6B74;padding:0 12px}
.arrow i{display:block;width:56px;border-top:2.4px solid #0B6B74;position:relative;margin-left:10px}
.arrow i:after{content:"";position:absolute;right:-2px;top:-7.2px;border-left:12px solid #0B6B74;border-top:6px solid transparent;border-bottom:6px solid transparent}
.repo{position:absolute;right:96px;bottom:88px;font:18px GeistMono;color:#0B6B74}
"""


def page(c: dict[str, Any]) -> str:
    fonts = "".join(
        font(n, w)
        for n, w in [
            ("Geist-Bold.woff2", 700),
            ("Geist-SemiBold.woff2", 600),
            ("Geist-Regular.woff2", 400),
            ("GeistMono-Regular.woff2", 400),
        ]
    )
    tiles = "".join(
        f'<div class="tile"><img src="data:image/svg+xml;base64,{b64(HERE / "icons" / (i + ".svg"))}">'
        f"<span>{name}</span></div>"
        for i, name in c["tiles"]
    )
    lz, aml = ("on", "") if c["current"] == "lz" else ("", "on")
    return (
        f'<!doctype html><html><head><meta charset="utf-8"><style>{fonts}{CSS}</style></head><body>'
        f'<div class="left"><div class="eyebrow">{SHIELD}{c["eyebrow"]}</div>'
        f"<h1>{'<br>'.join(c['title'])}</h1><p>{c['line']}</p></div>"
        f'<div class="tiles">{tiles}</div>'
        f'<div class="set"><span class="chip {lz}">Multi-cloud landing zones</span>'
        f'<span class="arrow">provides foundations for<i></i></span><span class="chip {aml}">AML agents</span></div>'
        f'<div class="repo">github.com/euginevd/{c["repo"]}</div></body></html>'
    )


def main() -> None:
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "docs" / "images" / "social.png").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "social.html"
        src.write_text(page(CONTENT), encoding="utf-8")
        shot = [
            "playwright",
            "screenshot",
            "--viewport-size=1280,640",
            "--wait-for-timeout=300",
            src.as_uri(),
            str(out),
        ]
        # A fixed command; its only inputs are this script's own HTML and output path.
        subprocess.run(shot, check=True)  # noqa: S603, S607
    print(out)


if __name__ == "__main__":
    main()
