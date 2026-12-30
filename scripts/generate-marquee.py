"""Builds assets/tech-stack-marquee.svg from assets/tech-icons/*.svg (in filename order). No dependencies."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H, BOX, GAP, SPEED, FADE, BG = 900, 76, 36, 76, 66, 130, "#0D0D0F"

files = sorted((ROOT / "assets/tech-icons").glob("*.svg"))
defs, row = "", ""
for i, f in enumerate(files):
    t = f.read_text(encoding="utf-8")
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", t, re.S)
    vb = re.search(r'viewBox="([^"]+)"', m[1])[1]
    inner = re.sub(r"<title>.*?</title>", "", m[2], flags=re.S)
    defs += f'<symbol id="i{i}" viewBox="{vb}">{inner}</symbol>'
    row += f'<use href="#i{i}" x="{i*GAP+(GAP-BOX)//2}" y="{(H-BOX)//2}" width="{BOX}" height="{BOX}"/>'
span = GAP * len(files)
out = ROOT / "assets/tech-stack-marquee.svg"
# heading and logo strip share one image, so GitHub cannot put a gap between them
HEAD = 60
title = (ROOT / "assets/title-stack.svg").read_text(encoding="utf-8")
title = title[title.index("<rect x="):title.rindex("</svg>")]
out.write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+HEAD}" viewBox="0 0 {W} {H+HEAD}">'
    f'<clipPath id="c"><rect width="{W}" height="{H+HEAD}" rx="12"/></clipPath><g clip-path="url(#c)">'
    f'<rect width="{W}" height="{H+HEAD}" fill="{BG}"/>'
    f'<svg width="{W}" height="{HEAD}" viewBox="0 8 900 {HEAD}">{title}</svg><g transform="translate(0 {HEAD})">'
    f'<style>.m{{animation:s {span/SPEED:.2f}s linear infinite}}@keyframes s{{to{{transform:translateX(-{span}px)}}}}'
    f'@media(prefers-reduced-motion:reduce){{.m{{animation:none}}}}</style>'
    f'<defs>{defs}<g id="r">{row}</g>'
    f'<linearGradient id="l"><stop stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
    f'<linearGradient id="g" x1="1" x2="0" href="#l"/></defs>'
    f'<rect width="{W}" height="{H}" fill="{BG}"/>'
    f'<g class="m" fill="#EF3434"><use href="#r"/><use href="#r" x="{span}"/></g>'
    f'<rect width="{FADE}" height="{H}" fill="url(#l)"/><rect x="{W-FADE}" width="{FADE}" height="{H}" fill="url(#g)"/></g></g></svg>',
    encoding="utf-8")
print(len(files), "logos,", round(out.stat().st_size / 1e3), "KB")
