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

# ---------- cover art: red banners with animated icons, 544 x 290 each ----------
W, INK = "#FFFFFF", "#17171A"
CSS = (".bob{animation:bob 3s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-12px)}}"
       ".spin{animation:spin 14s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
       ".sway{animation:sway 2.4s ease-in-out infinite}@keyframes sway{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(12deg)}}"
       ".blink{animation:blink 3.5s infinite;transform-box:fill-box;transform-origin:center}@keyframes blink{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}"
       ".pulse{animation:pulse 1.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}"
       ".grow{animation:grow 3s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}@keyframes grow{50%{transform:scaleY(.35)}}")

def at(x, y, inner, cls="", delay=0):
    """Place an icon, animating it around its own centre."""
    return f'<g transform="translate({x} {y})"><g class="{cls}" style="animation-delay:-{delay}s">{inner}</g></g>'

def red():
    rings = "".join(f'<circle cx="272" cy="145" r="{r}" fill="none" stroke="{W}" stroke-opacity=".09" stroke-width="2"/>' for r in (100, 160, 225, 295))
    return f'<linearGradient id="r" x2="1" y2="1"><stop stop-color="{RED}"/><stop offset="1" stop-color="#9E1C1C"/></linearGradient>' + box(0, 0, 544, 290, "url(#r)") + rings

def line(d, w=8, col=W):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def art_404():
    bag = f'<path d="M-72 -46H72L84 88H-84Z" fill="{W}"/>' + line("M-34 -46V-62a34 34 0 0 1 68 0V-46", 10) + text("404", 0, 40, 50, "Bold", DEEP, "middle")
    hanger = line("M0 -36a10 10 0 1 1 10 10L0 -16V-6M0 -6L-46 28H46Z", 7)
    tag = f'<path d="M-24 0L0 -26L24 0V48H-24Z" fill="{INK}"/><circle cy="-6" r="6" fill="{W}"/>' + line("M-12 18H12M-12 32H12", 4)
    return red() + at(272, 145, bag, "bob") + at(98, 132, hanger, "sway") + at(440, 124, tag, "sway", 1.2), CSS

def art_impasto():
    pz = f'<circle r="96" fill="{W}"/><circle r="78" fill="none" stroke="{RED}" stroke-width="5"/>'
    pz += "".join(line(f"M0 0L{96*math.cos(math.radians(a)):.0f} {96*math.sin(math.radians(a)):.0f}", 4, RED) for a in range(0, 360, 60))
    pz += "".join(f'<circle cx="{48*math.cos(math.radians(a)):.0f}" cy="{48*math.sin(math.radians(a)):.0f}" r="13" fill="{DEEP}"/>' for a in range(30, 390, 60))
    fork = line("M-18 -54V-22a18 18 0 0 0 36 0V-54M0 -54V60", 8)
    knife = line("M0 60V-54C26 -40 26 -4 0 6", 8)
    return red() + at(272, 145, pz, "spin") + at(92, 145, fork, "bob") + at(452, 145, knife, "bob", 1.5), CSS

def art_dashboard():
    b = red() + box(92, 34, 360, 222, W, 18) + box(92, 34, 360, 38, INK, 18) + box(92, 56, 360, 16, INK)
    b += "".join(f'<circle cx="{114+i*20}" cy="53" r="6" fill="{c}"/>' for i, c in enumerate((RED, W, MUTE)))
    b += box(92, 72, 58, 184, "#F3E3E3")
    for i, y in enumerate((100, 136, 172, 208)):
        b += box(108, y, 26, 22, RED if i == 0 else "#D9A9A9", 6)
    gear = "".join(f'<rect x="-6" y="-31" width="12" height="14" rx="3" fill="{RED}" transform="rotate({a})"/>' for a in range(0, 360, 45))
    gear += f'<circle r="18" fill="none" stroke="{RED}" stroke-width="11"/>'
    bell = f'<path d="M-22 16C-14 8 -18 -22 0 -22S14 8 22 16Z" fill="{RED}"/><circle cy="24" r="6" fill="{RED}"/><circle cx="16" cy="-18" r="8" class="pulse" fill="{INK}"/>'
    cart = line("M-28 -20H-18L-10 10H20L27 -10H-14", 6, RED) + f'<circle cx="-6" cy="22" r="5" fill="{RED}"/><circle cx="17" cy="22" r="5" fill="{RED}"/>'
    b += at(202, 112, gear, "spin") + at(302, 114, bell, "sway") + at(400, 112, cart, "bob")
    for i, h in enumerate((38, 62, 48, 84, 58, 74)):
        b += f'<rect class="grow" style="animation-delay:-{i*.45:.2f}s" x="{178+i*42}" y="{238-h}" width="24" height="{h}" rx="5" fill="{RED if i % 2 == 0 else DEEP}"/>'
    return b, CSS

def art_tixora():
    bot = line("M0 -74V-100", 8) + f'<circle class="pulse" cy="-106" r="12" fill="{W}"/>'
    bot += box(-112, -28, 24, 56, W, 10) + box(88, -28, 24, 56, W, 10) + box(-92, -74, 184, 148, W, 38) + box(-70, -48, 140, 72, INK, 24)
    bot += "".join(f'<rect class="blink" x="{x}" y="-27" width="22" height="30" rx="11" fill="{RED}"/>' for x in (-42, 20))
    bot += line("M-28 46Q0 62 28 46", 7, RED)
    shape = "M-46 -28H46V-10A10 10 0 0 0 46 10V28H-46V10A10 10 0 0 0 -46 -10Z"
    ticket = f'<path d="{shape}" fill="{INK}"/>' + line("M-22 -8H22M-22 8H8", 5)
    chat = f'<path d="M-46 -32H46V22H-14L-34 40V22H-46Z" fill="{W}"/>' + "".join(f'<circle class="pulse" style="animation-delay:-{i*.3}s" cx="{x}" cy="-5" r="7" fill="{RED}"/>' for i, x in enumerate((-22, 0, 22)))
    return red() + at(272, 158, bot, "bob") + at(82, 150, ticket, "sway") + at(462, 118, chat, "bob", 1.5), CSS

# ---------- grid ----------
CARD_W, CARD_H, BTN_H = 600, 396, 96

HEAD = 84  # the section heading lives inside the first row of cards, so it can never fall out of line

def card(slug, art, title, kind, left, top):
    body, css = art()
    off = HEAD if top else 0
    b = panel(CARD_W, CARD_H + off, left, not left, top=top)
    if top and left:
        b += box(32, 28, 8, 30, RED) + text("Featured projects", 64, 56, 37, "Bold")
    b += f'<g transform="translate(0 {off})">'
    b += box(14, 14, 572, 382 + 40, BG2, 14)  # card continues into the button slice
    b += f'<clipPath id="a"><rect x="28" y="28" width="544" height="290" rx="10"/></clipPath>'
    b += f'<g clip-path="url(#a)"><g transform="translate(28 28)">{body}</g></g>'
    b += text(title, 30, 355, 28, "Bold") + text(kind, 30, 385, 17, "Medium", RED)
    save(OUT / f"{slug}.svg", CARD_W, CARD_H + off, b + "</g>", css)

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

card("404-store", art_404, "404 Store", "Streetwear e-commerce concept", True, True)
card("impasto", art_impasto, "IMPASTO", "Restaurant website", False, True)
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
