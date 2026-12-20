# Images

The README diagrams are draw.io files, in the same design system as [landing-zones](https://github.com/euginevd/landing-zones/tree/main/docs/images). Open the `.drawio` file in [draw.io](https://www.drawio.com/) (desktop, web or the VS Code extension), edit it, then export it over the `.svg` beside it: File, Export as, SVG, with "Include a copy of my diagram" off and a 40px border. Then run the landing zone's `scripts/docs/svg-for-github.py` over it. GitHub serves SVGs opened on their own with a policy that blocks embedded images and fonts, so the script inlines each icon and adds system font fallbacks.

| Diagram | Source | Export |
| --- | --- | --- |
| How an alert flows | [workflow.drawio](workflow.drawio) | [workflow.svg](workflow.svg) |
| What it builds | [architecture.drawio](architecture.drawio) | [architecture.svg](architecture.svg) |
| Trust boundaries | Hand-written SVG, edit it directly | [trust-boundaries.svg](trust-boundaries.svg) |

The diagrams follow one design system: an off-white paper background (#F6F7F5), white cards with a light rule (#DDE3E0), ink text (#111716), grey secondary text (#5E6865), a teal accent (#0B6B74) used sparingly, Geist for all text and Geist Mono for small labels, and no background pattern. The AWS account is a dashed orange (#FF9900) boundary, as in the landing zone. Keep text short and at 13px or more. The exported SVGs embed those fonts (SIL Open Font Licence), and fall back to system sans fonts where GitHub blocks them.

Icons come from the official AWS Architecture Icons shipped with draw.io, plus the landing zone's own line icons. AWS names and logos are trademarks of Amazon.com, Inc., used only to identify the platform and its services.
