"""Builds the Featured projects grid (heading, cards, buttons) and the About card.
The grid is sliced SVGs placed edge to edge, so every part stays clickable without a table.
Needs: pip install fonttools, plus Poppins (set FONT_DIR if elsewhere)."""
import os, pathlib, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
FD = pathlib.Path(os.environ.get("FONT_DIR", "/usr/share/fonts/truetype/google-fonts"))
BG, BG2, RED, DEEP, TXT, MUTE, LINE = "#0D0D0F", "#17171A", "#EF3434", "#C62828", "#F5F5F5", "#929292", "#292929"
FONTS = {w: TTFont(FD / f"Poppins-{w}.ttf") for w in ("Regular", "Medium", "Bold")}
OUT = ROOT / "assets/grid"; OUT.mkdir(exist_ok=True)

def width(s, size, w="Regular"):
    f = FONTS[w]; gs, cm = f.getGlyphSet(), f.getBestCmap()
    return sum(gs[cm[ord(c)]].width for c in s) * size / f["head"].unitsPerEm

def text(s, x, y, size, w="Regular", fill=TXT, anchor="start"):
    f = FONTS[w]; gs, cm = f.getGlyphSet(), f.getBestCmap(); k = size / f["head"].unitsPerEm
    if anchor == "middle": x -= width(s, size, w) / 2
    out = ""
    for c in s:
        g = gs[cm[ord(c)]]; p = SVGPathPen(gs); g.draw(p)
        if p.getCommands():
            out += f'<path transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})" d="{p.getCommands()}"/>'
        x += g.width * k
    return f'<g fill="{fill}">{out}</g>'

def box(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'

def save(path, w, h, body, css=""):
    if css: css = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{css}{body}</svg>', encoding="utf-8")

def panel(w, h, left=True, right=True, top=False, bottom=False, r=18):
    """Slice of one continuous panel: only the outer edges get a border or round corners."""
    x0, x1 = (1 if left else -40), (w - 1 if right else w + 40)
    y0, y1 = (1 if top else -40), (h - 1 if bottom else h + 40)
    return box(x0, y0, x1 - x0, y1 - y0, BG, r, f'stroke="{LINE}" stroke-width="2"')

# ---------- cover art, 544 x 290 each ----------
def art_404():
    hoodie = ('M62 10 Q90 -8 118 10 L150 28 L178 112 L150 124 L136 82 L138 190 L42 190 L44 82 '
              'L30 124 L2 112 L30 28 Z')
    b = box(0, 0, 544, 290, "#EDEDEB")
    b += text("404", 24, 190, 150, "Bold", "#111111") + text("Streetwear. New season.", 30, 224, 18, "Medium", "#55555A")
    b += box(30, 244, 118, 28, "#111111", 3) + text("Shop now", 89, 263, 13, "Medium", "#FFFFFF", "middle")
    b += (f'<g class="f" transform="translate(342 52)"><g><path d="{hoodie}" fill="#151517"/>'
          f'<path d="M62 10 Q90 52 118 10 Q90 -2 62 10Z" fill="#2E2E33"/>'
          f'<path d="M62 134H118L128 172H52Z" fill="#242428"/>'
          f'<path d="M78 36V74M102 36V74" stroke="#EDEDEB" stroke-width="3"/>'
          + text("404", 90, 110, 30, "Bold", "#FFFFFF", "middle") + '</g></g>')
    tick = "".join(text("404.eg   free delivery   new drop", x, 18, 12, "Medium", "#FFFFFF") for x in (0, 290, 580))
    b += box(0, 0, 544, 26, "#111111") + f'<g class="t">{tick}</g>'
    return b, (".f>g{animation:f 4s ease-in-out infinite}@keyframes f{50%{transform:translateY(-10px)}}"
               ".t{animation:t 12s linear infinite}@keyframes t{to{transform:translateX(-290px)}}")

def art_impasto():
    cream, orange, brown = "#FFF5EA", "#F15A29", "#3A231C"
    b = box(0, 0, 544, 290, cream) + text("IMPASTO", 28, 46, 22, "Bold", orange)
    b += text("Pizza & Pasta", 28, 128, 33, "Bold", brown) + text("Made fresh.", 28, 170, 33, "Bold", orange)
    b += text("Modern Italian kitchen", 30, 204, 15, fill="#7A625A")
    b += box(28, 226, 138, 34, orange, 17) + text("Explore menu", 97, 248, 13, "Medium", "#FFFFFF", "middle")
    p = '<circle r="112" fill="#D9933F"/><circle r="96" fill="#C9401F"/><circle r="88" fill="#F7C65B"/>'
    for i in range(6):
        a = math.radians(i * 60)
        p += f'<path d="M0 0L{112*math.cos(a):.1f} {112*math.sin(a):.1f}" stroke="{cream}" stroke-width="2" opacity=".7"/>'
    for i in range(6):
        a = math.radians(i * 60 + 30); x, y = 54 * math.cos(a), 54 * math.sin(a)
        p += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="#B8321B"/><circle cx="{x-5:.1f}" cy="{y-5:.1f}" r="3" fill="#E4654A"/>'
    for x, y, a in ((2, -28, 20), (30, 8, -50), (-26, 14, 70), (-6, 74, -20), (-70, -22, 40)):
        p += f'<ellipse cx="{x}" cy="{y}" rx="12" ry="6" fill="#3F7D3A" transform="rotate({a} {x} {y})"/>'
    b += f'<g transform="translate(406 148)"><g class="s">{p}</g></g>'
    return b, ".s{animation:s 24s linear infinite}@keyframes s{to{transform:rotate(360deg)}}"

def art_dashboard():
    orange, ink, grey = "#F15A29", "#2B2321", "#8A807C"
    b = box(0, 0, 544, 290, "#FBF6F1") + box(0, 0, 112, 290, "#FFFFFF") + text("IMPASTO", 18, 34, 15, "Bold", orange)
    b += box(10, 52, 92, 28, orange, 8) + text("Overview", 22, 71, 12, "Medium", "#FFFFFF")
    for i, n in enumerate(("Orders", "Menu", "Tables", "Settings")):
        b += text(n, 22, 108 + i * 34, 12, "Medium", grey)
    b += text("Good morning, Chef.", 132, 36, 19, "Bold", ink)
    b += box(424, 18, 102, 26, "#FFFFFF", 13) + f'<circle class="p" cx="440" cy="31" r="5" fill="#2E9E5B"/>' + text("Open", 454, 36, 12, "Medium", ink)
    for i, (v, n) in enumerate((("48", "Orders"), ("12", "Preparing"), ("7", "Tables"))):
        x = 132 + i * 134
        b += box(x, 58, 126, 66, "#FFFFFF", 10) + text(v, x + 14, 92, 24, "Bold", orange if i == 0 else ink) + text(n, x + 14, 113, 11, "Medium", grey)
    b += box(132, 136, 394, 138, "#FFFFFF", 10) + text("Sales this week", 148, 160, 12, "Medium", ink)
    for i, h in enumerate((38, 56, 44, 68, 60, 88, 76)):
        b += f'<rect class="b" style="animation-delay:{i*.12:.2f}s" x="{156+i*52}" y="{260-h}" width="28" height="{h}" rx="5" fill="{orange if i == 5 else "#F9B89F"}"/>'
    return b, (".b{transform-box:fill-box;transform-origin:bottom;animation:g 5s ease-in-out infinite}"
               "@keyframes g{0%{transform:scaleY(.25)}18%,100%{transform:scaleY(1)}}"
               ".p{animation:p 2s infinite}@keyframes p{50%{opacity:.25}}")

def art_tixora():
    v, lav = "#7C4DFF", "#C9B8FF"
    b = box(0, 0, 544, 290, "#140F26")
    b += text("Tixora", 30, 66, 40, "Bold") + text("Ticket support for Discord", 32, 96, 15, fill=lav)
    ticket = "M0 0H190V34A16 16 0 0 0 190 66V100H0V66A16 16 0 0 0 0 34Z"
    b += (f'<g transform="translate(34 140) rotate(-7)"><path d="{ticket}" fill="{v}"/>'
          f'<path d="M140 10V90" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="6 7"/>'
          + text("Ticket", 26, 48, 26, "Bold") + text("#0042", 26, 74, 15, "Medium", "#E7DEFF") + '</g>')
    for i, (y, w, who, msg, col) in enumerate(((34, 234, "Member", "I need help, please", "#241C42"),
                                              (112, 244, "Tixora", "Ticket opened for you", "#33256B"),
                                              (190, 222, "Support", "On it right now", "#241C42"))):
        x = 272 if i != 1 else 280
        b += (f'<g class="c" style="animation-delay:{i*.9:.1f}s">' + box(x, y, w, 64, col, 14)
              + f'<circle cx="{x+30}" cy="{y+32}" r="15" fill="{(lav, v, RED)[i]}"/>'
              + text(who, x + 56, y + 27, 13, "Bold", lav) + text(msg, x + 56, y + 48, 13) + '</g>')
    return b, ".c{animation:c 7s ease-out infinite both}@keyframes c{0%{opacity:0}8%,92%{opacity:1}100%{opacity:0}}"

# ---------- grid ----------
CARD_W, CARD_H, BTN_H = 600, 396, 96

def card(slug, art, title, kind, left, top):
    body, css = art()
    b = panel(CARD_W, CARD_H, left, not left, top=False)
    b += box(14, 14, 572, 382 + 40, BG2, 14)  # card continues into the button slice
    b += f'<clipPath id="a"><rect x="28" y="28" width="544" height="290" rx="10"/></clipPath>'
    b += f'<g clip-path="url(#a)"><g transform="translate(28 28)">{body}</g></g>'
    b += text(title, 30, 355, 28, "Bold") + text(kind, 30, 385, 17, "Medium", RED)
    save(OUT / f"{slug}.svg", CARD_W, CARD_H, b, css)

ICON_GH = ''.join(__import__("re").findall(r"<path[^>]*/>", (ROOT / "assets/tech-icons/27-github.svg").read_text()))

def button(x, w, label, icon, primary):
    b = box(x, 12, w, 54, RED if primary else BG, 12, f'stroke="{RED}" stroke-width="3"')
    tw = width(label, 22, "Medium"); sx = x + (w - tw - 34) / 2
    if icon == "demo":
        b += f'<path d="M{sx+3} 29L{sx+22} 39L{sx+3} 49Z" fill="#FFFFFF"/>'
    else:
        b += f'<g transform="translate({sx} 27)" fill="{RED}">{ICON_GH.replace("#EF3434", RED)}</g>'
    return b + text(label, sx + 34, 47, 22, "Medium", "#FFFFFF" if primary else TXT)

def strip(name, w, left, right, bottom, buttons):
    b = panel(w, BTN_H, left, right, bottom=bottom)
    cx0, cx1 = (-30 if name.endswith("-repo") and w == 300 else 14), (w + 30 if name.endswith("-demo") else w - 14)
    b += box(cx0, -30, cx1 - cx0, 110, BG2, 14) + buttons
    save(OUT / f"{name}.svg", w, BTN_H, b)

# heading: same look as the Technology stack bar
save(OUT / "head.svg", 1200, 84,
     panel(1200, 84, top=True) + box(32, 28, 8, 30, RED) + text("Featured projects", 64, 56, 37, "Bold"))

card("404-store", art_404, "404 Store", "Streetwear e-commerce concept", True, False)
card("impasto", art_impasto, "IMPASTO", "Restaurant website", False, False)
card("impasto-dashboard", art_dashboard, "IMPASTO Dashboard", "Restaurant admin interface", True, False)
card("tixora", art_tixora, "Tixora Ticket Bot", "Discord support bot", False, False)

for slug, left, bottom in (("404-store", True, False), ("impasto", False, False), ("impasto-dashboard", True, True)):
    strip(f"{slug}-demo", 300, left, False, bottom, button(28, 264, "Live demo", "demo", True))
    strip(f"{slug}-repo", 300, False, not left, bottom, button(8, 264, "Repository", "gh", False))
strip("tixora-repo", 600, False, True, True, button(28, 544, "Repository", "gh", False))

# ---------- About: heading and text in one card ----------
lines = ["I’m a full-stack developer and the founder and CEO of AMRIX.",
         "I work across the frontend and backend, turning ideas into web",
         "applications, APIs, integrations, automation and bots.",
         "My current focus is sharpening my engineering skills and",
         "building projects that solve real problems."]
b = panel(1200, 380, top=True, bottom=True) + box(32, 28, 8, 30, RED) + text("About and experience", 64, 56, 37, "Bold")
b += box(32, 90, 1136, 260, BG2, 14)
for i, s in enumerate(lines):
    b += text(s, 64, 140 + i * 45 + (14 if i >= 3 else 0), 29, fill=TXT)
save(ROOT / "assets/about.svg", 1200, 380, b)
