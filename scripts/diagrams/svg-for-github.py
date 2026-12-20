#!/usr/bin/env python3
"""Make exported diagram SVGs render when opened straight from GitHub.

raw.githubusercontent.com serves SVGs with `default-src 'none'`, which blocks
data: URI images and fonts. This inlines every embedded SVG icon as a nested
<svg> and adds system font fallbacks. Safe to run more than once.

usage: scripts/diagrams/svg-for-github.py docs/images/*.svg
"""

import base64
import re
import sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)

FONTS = {
    "Newsreader": "Newsreader, Georgia, 'Times New Roman', serif",
    "Geist": "Geist, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif",
    "'Geist Mono'": "'Geist Mono', ui-monospace, Menlo, Consolas, monospace",
}
IMAGE = re.compile(r'<image\b([^>]*?)\s(?:xlink:)?href="data:image/svg\+xml;base64,([^"]+)"([^>]*?)/>')
PAINT = (
    "fill",
    "fill-rule",
    "fill-opacity",
    "stroke",
    "stroke-width",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-miterlimit",
    "color",
    "clip-rule",
)
ATTR = re.compile(r'([\w:-]+)="([^"]*)"')


def icon(attrs, payload, n):
    root = ET.fromstring(base64.b64decode(payload))
    p = f"i{n}-"
    ids = {e.get("id") for e in root.iter() if e.get("id")}
    for e in root.iter():
        if e.get("id"):
            e.set("id", p + e.get("id"))
        if e.get("class"):
            e.set("class", " ".join(p + c for c in e.get("class").split()))
        for k, v in list(e.attrib.items()):
            v2 = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})" if m.group(1) in ids else m.group(0), v)
            if k in ("href", f"{{{XLINK}}}href") and v.startswith("#") and v[1:] in ids:
                v2 = "#" + p + v[1:]
            if v2 != v:
                e.set(k, v2)
        if e.tag == f"{{{SVG}}}style" and e.text:
            css = re.sub(r"\.([A-Za-z_][\w-]*)", lambda m: "." + p + m.group(1), e.text)
            e.text = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m.group(1)})", css)
    vb = root.get("viewBox")
    if not vb:
        w = re.sub(r"[a-z%]+$", "", root.get("width", "24"))
        h = re.sub(r"[a-z%]+$", "", root.get("height", "24"))
        vb = f"0 0 {w} {h}"
    a = dict(ATTR.findall(attrs))
    keep = " ".join(
        f'{k}="{v}"' for k, v in a.items() if k in ("id", "x", "y", "width", "height", "transform", "opacity", "style")
    )
    par = a.get("preserveAspectRatio", "xMidYMid meet")
    paint = "".join(f' {k}="{v}"' for k, v in root.attrib.items() if k in PAINT)
    inner = "".join(ET.tostring(c, encoding="unicode") for c in root)
    inner = inner.replace(' xmlns="http://www.w3.org/2000/svg"', "").replace(
        ' xmlns:xlink="http://www.w3.org/1999/xlink"', ""
    )
    if "transform" in a:
        keep = keep.replace(f'transform="{a["transform"]}"', "")
        return f'<g transform="{a["transform"]}"><svg {keep} viewBox="{vb}" preserveAspectRatio="{par}" overflow="visible"{paint}>{inner}</svg></g>'
    return f'<svg {keep} viewBox="{vb}" preserveAspectRatio="{par}" overflow="visible"{paint}>{inner}</svg>'


def fix(path):
    s = open(path, encoding="utf-8").read()
    n = [0]

    def sub(m):
        n[0] += 1
        return icon(m.group(1) + " " + m.group(3), m.group(2), n[0])

    s = IMAGE.sub(sub, s)
    for name, stack in FONTS.items():
        s = s.replace(f'font-family="{name}"', f'font-family="{stack}"').replace(
            f"font-family: {name};", f"font-family: {stack};"
        )
    if "data:image" in s:
        sys.exit(f"{path}: an image that is not an SVG is still a data URI; export it as SVG")
    open(path, "w", encoding="utf-8").write(s)
    print(f"{path}: {n[0]} icons inlined")


for f in sys.argv[1:]:
    fix(f)
