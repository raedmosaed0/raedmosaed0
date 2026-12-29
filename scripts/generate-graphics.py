"""Builds banner, AMRIX card, section titles and project cards. Text becomes vector paths.
Needs: pip install fonttools pillow cairosvg, plus Poppins (set FONT_DIR if elsewhere)."""
import base64, io, os, pathlib, cairosvg
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image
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

for name, label in (("projects", "Featured projects"), ("stack", "Technology stack"), ("stats", "GitHub activity"),
                    ("about", "About and experience"), ("contact", "Get in touch")):
    (ROOT / f"assets/title-{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="70" viewBox="0 0 1200 70">'
        f'<rect y="14" width="1200" height="54" rx="10" fill="{BG}"/><rect x="24" y="30" width="6" height="22" fill="{RED}"/>'
        + text(label, 48, 51, 28, "Bold") + "</svg>")

def shot(name, w, h):
    im = Image.open(ROOT / f"assets/projects/shots/{name}.png").convert("RGB")
    s = (min if name == "tixora" else max)(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = Image.new("RGB", (w, h), BG2); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2 if name == "tixora" else 0))
    b = io.BytesIO(); c.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def card(name, title, kind, wide=False):
    w, h, ih = (1200, 660, 540) if wide else (600, 420, 310)
    if (ROOT / f"assets/projects/shots/{name}.png").exists():
        art = f'<image x="16" y="16" width="{w-32}" height="{ih}" href="{shot(name, w-32, ih)}"/>'
    else:  # no screenshot yet: typographic cover
        art = (f'<rect x="16" y="16" width="{w-32}" height="{ih}" fill="{BG2}"/>'
               + text(title, 190, 195, 84, "Bold") + f'<rect x="194" y="222" width="212" height="6" fill="{RED}"/>')
    body = art + f'<rect x="16" y="{ih+16}" width="{w-32}" height="4" fill="{RED}"/>' \
         + text(title, 26, h-48, 34 if wide else 30, "Bold") + text(kind, 26, h-18, 18, "Medium", RED)
    out = f"assets/projects/{name}.svg"; svg(out, w, h, body)
    cairosvg.svg2png(url=str(ROOT / out), write_to=str(ROOT / out.replace(".svg", ".png")))
    (ROOT / out).unlink()

card("404-store", "404 Store", "Streetwear e-commerce concept", True)
card("impasto", "IMPASTO", "Restaurant website")
card("impasto-dashboard", "IMPASTO Dashboard", "Restaurant admin interface")
card("publi", "Publi", "Details coming")
card("tixora", "Tixora Ticket Bot", "Discord support bot")
