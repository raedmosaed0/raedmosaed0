"""Builds banner, AMRIX card, section titles and buttons. Text becomes vector paths.
Needs: pip install fonttools, plus Poppins (set FONT_DIR if elsewhere)."""
import os, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
ROOT = pathlib.Path(__file__).resolve().parent.parent
FD = pathlib.Path(os.environ.get("FONT_DIR", "/usr/share/fonts/truetype/google-fonts"))
BG, BG2, RED, DEEP, TXT, MUTE, LINE = "#0D0D0F", "#141416", "#EF3434", "#C62828", "#F5F5F5", "#929292", "#292929"
FONTS = {w: TTFont(FD / f"Poppins-{w}.ttf") for w in ("Regular", "Medium", "Bold")}

def text(s, x, y, size, w="Regular", fill=TXT, spacing=0):
    f = FONTS[w]; gs = f.getGlyphSet(); cm = f.getBestCmap(); k = size / f["head"].unitsPerEm
    out, cx = "", 0
    for ch in s:
        g = cm[ord(ch)]; p = SVGPathPen(gs); gs[g].draw(p)
        out += f'<path transform="translate({x+cx:.1f} {y}) scale({k} {-k})" d="{p.getCommands()}"/>'
        cx += gs[g].width * k + spacing
    return f'<g fill="{fill}">{out}</g>'

def svg(path, w, h, body, css=""):
    (ROOT / path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<style>{css}</style><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{BG}" stroke="{LINE}" stroke-width="2"/>{body}</svg>')

# Banner: name, identity and an isometric three-layer stack (interface, server, data)
layers = ""
for i, (y, col) in enumerate(((250, LINE), (190, DEEP), (130, RED))):
    layers += (f'<g class="l" style="animation-delay:-{i*1.3}s"><path d="M990 {y-62}L1110 {y}L990 {y+62}L870 {y}Z" '
               f'fill="{BG2}" fill-opacity=".92" stroke="{col if i else "#4A4A4A"}" stroke-width="3"/></g>')
css = ".l{animation:f 4s ease-in-out infinite}@keyframes f{50%{transform:translateY(-9px)}}@media(prefers-reduced-motion:reduce){.l{animation:none}}"
svg("assets/banner.svg", 1200, 400,
    f'<rect x="70" y="70" width="44" height="5" fill="{RED}"/>' + text("FULL-STACK DEVELOPER", 130, 80, 19, "Medium", RED, 4)
    + text("Raed Mosaed", 66, 192, 96, "Bold") 
    + text("Founder & CEO at AMRIX", 70, 248, 30, "Medium")
    + text("Building digital experiences, modern web applications,", 70, 305, 22, fill=MUTE)
    + text("and scalable digital solutions.", 70, 339, 22, fill=MUTE) + layers, css)

svg("assets/amrix/amrix-card.svg", 1200, 340,
    f'<rect x="1" y="50" width="8" height="240" fill="{RED}"/>'
    + text("AMRIX", 66, 138, 92, "Bold", spacing=10) + f'<rect x="70" y="164" width="90" height="5" fill="{RED}"/>'
    + text("Digital Solutions, Built to Scale.", 70, 214, 30, "Medium")
    + text("Modern websites, web applications, software products, automation,", 70, 261, 21, fill=MUTE)
    + text("AI-powered solutions and custom digital experiences.", 70, 293, 21, fill=MUTE)
    + text("FOUNDER & CEO", 906, 92, 19, "Medium", RED, 3) + text("Raed Mosaed", 906, 128, 28, "Medium")
    + text("amrix.org", 906, 292, 24, "Medium", RED))

for name, label in (("stack", "Technology stack"), ("stats", "GitHub activity"), ("contact", "Get in touch")):
    (ROOT / f"assets/title-{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="70" viewBox="0 0 1200 70">'
        f'<rect y="14" width="1200" height="54" rx="10" fill="{BG}"/><rect x="24" y="30" width="6" height="22" fill="{RED}"/>'
        + text(label, 48, 51, 28, "Bold") + "</svg>")

def button(name, label, icon, primary=False):
    f = FONTS["Medium"]; cm = f.getBestCmap(); k = 17 / f["head"].unitsPerEm
    tw = sum(f.getGlyphSet()[cm[ord(c)]].width for c in label) * k
    w = round(tw + 66); ink = "#FFFFFF" if primary else TXT; col = "#FFFFFF" if primary else RED
    (ROOT / f"assets/buttons/{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="40" viewBox="0 0 {w} 40">'
        f'<rect x="1" y="1" width="{w-2}" height="38" rx="9" fill="{RED if primary else BG}" stroke="{RED}" stroke-width="2"/>'
        f'<g transform="translate(18 11) scale(.75)" fill="{col}">{ICONS[icon].replace("COL", col)}</g>'
        + text(label, 46, 26, 17, "Medium", ink) + "</svg>")

def brand(path):
    return "".join(__import__("re").findall(r"<path[^>]*/>", (ROOT / path).read_text()))

line = 'fill="none" stroke="COL" stroke-width="2" stroke-linejoin="round"'
ICONS = {
    "github": brand("assets/tech-icons/27-github.svg"),
    "instagram": brand("assets/buttons/instagram-logo.svg"),
    "web": f'<g {line}><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2c-7 6-7 14 0 20M12 2c7 6 7 14 0 20"/></g>',
    "mail": f'<g {line}><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M3 6l9 7 9-7"/></g>',
    "user": f'<g {line}><circle cx="12" cy="8" r="5"/><path d="M3 22c1-10 17-10 18 0"/></g>',
    "demo": '<path d="M5 2l17 10L5 22z"/>',
}
for args in (("github", "GitHub", "github"), ("website", "amrix.org", "web", True), ("portfolio", "Portfolio", "user"),
             ("email", "Email", "mail"), ("instagram", "Instagram", "instagram"),
             ("demo", "Live demo", "demo", True), ("repo", "Repository", "github")):
    button(*args)
