"""Regenerates assets/, README.md and preview.html.  Run: python3 src/build.py
Needs: pip install fonttools, plus Poppins TTF files (set FONT_DIR)."""
import os, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
FD = os.environ.get("FONT_DIR", "/usr/share/fonts/truetype/google-fonts")
F = {w: TTFont(f"{FD}/Poppins-{w}.ttf") for w in ("Bold", "Medium", "Regular")}
BG, PANEL, OR, WARM, INK, MUTE, LINE = "#101012", "#17171A", "#E11D2E", "#FF5A5F", "#F3EEE8", "#9C948D", "#2C2A2B"

def text(s, x, y, size, w="Bold", fill=INK, maxw=None, extra=""):
    """Text converted to paths, so it looks identical on every machine."""
    f = F[w]; gs = f.getGlyphSet(); cm = f.getBestCmap(); k = size / f["head"].unitsPerEm
    out, adv = [], 0
    for c in s:
        g = cm[ord(c)]; p = SVGPathPen(gs); gs[g].draw(p)
        out.append(f'<path transform="translate({adv})" d="{p.getCommands()}"/>'); adv += gs[g].width
    if maxw: k = min(k, maxw / adv)
    return f'<g transform="translate({x} {y}) scale({k:.4f} {-k:.4f})" fill="{fill}" {extra}>{"".join(out)}</g>'

CSS = """.flow{stroke-dasharray:14 220;animation:flow 5s linear infinite}@keyframes flow{to{stroke-dashoffset:-468}}
.float{animation:float 6s ease-in-out infinite}@keyframes float{50%{transform:translateY(-10px)}}
.pulse{animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}
.draw{stroke-dasharray:60 12;animation:draw 3s linear infinite}@keyframes draw{to{stroke-dashoffset:-72}}
.wave{animation:wave 3s ease-in-out infinite}@keyframes wave{50%{opacity:.7}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}"""

def save(name, w, h, body, label):
    for folder, css in (("assets", CSS), ("assets/static", "")):
        p = ROOT / folder; p.mkdir(parents=True, exist_ok=True)
        (p / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{css}</style>{body}</svg>')

def path(d, c=LINE, sw=2, cls="", extra=""):
    return f'<path class="{cls}" d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def route(d, delay=0):  # quiet track + soft glow + travelling signal
    s = f'style="animation-delay:-{delay}s"'
    return path(d) + path(d, OR, 9, "flow", s + ' opacity=".22"') + path(d, WARM, 3, "flow", s)
def node(x, y, r=6, d=0):
    return f'<circle cx="{x}" cy="{y}" r="{r*2.6}" fill="{OR}" opacity=".14" class="pulse" style="animation-delay:-{d}s"/><circle cx="{x}" cy="{y}" r="{r}" fill="{BG}" stroke="{OR}" stroke-width="2.5"/>'
def poly(pts, fill, stroke="none", extra=""):
    return f'<polygon points="{" ".join(f"{a},{b}" for a,b in pts)}" fill="{fill}" stroke="{stroke}" stroke-linejoin="round" {extra}/>'
def slab(x, y, w, t, top, edge):
    h = w / 2
    return (poly([(x-w,y),(x,y+h),(x,y+h+t),(x-w,y+t)], "#1B1A1C", edge) +
            poly([(x+w,y),(x,y+h),(x,y+h+t),(x+w,y+t)], "#141315", edge) +
            poly([(x,y-h),(x+w,y),(x,y+h),(x-w,y)], top, edge))
def frame(w, h): return f'<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>'

# Hero: the name beside an exploded view of a full stack
grid = "".join(path(f"M{x} 0V480", "#1A191B", 1) for x in range(80, 1200, 80))
glow = f'<defs><radialGradient id="g"><stop stop-color="{OR}" stop-opacity=".34"/><stop offset="1" stop-color="{OR}" stop-opacity="0"/></radialGradient><linearGradient id="t" x2="1" y2="1"><stop stop-color="{WARM}"/><stop offset="1" stop-color="{OR}"/></linearGradient></defs>'
layers = ""
for i, y in reversed(list(enumerate((115, 215, 315)))):  # bottom first
    s = slab(950, y, 150, 18, "url(#t)" if i == 0 else PANEL, OR if i == 0 else "#4A4441")
    if i == 0: s += "".join(path(f"M{890+k*24} {y-4+k*12}l55 -27", BG, 7) for k in range(3))
    if i == 1: s += path(f"M895 {y}l55 -28 55 28 -55 28z", WARM, 2, "draw")
    if i == 2: s += "".join(node(950+dx, y+dy, 5, abs(dx)/40) for dx, dy in ((-60,0),(0,-30),(60,0),(0,30)))
    layers += f'<g class="float" style="animation-delay:-{i*1.2}s">{s}</g>'
save("hero", 1200, 480, glow + frame(1200,480) + grid + '<circle cx="950" cy="240" r="330" fill="url(#g)"/>'
     + route("M0 438H650C730 438 720 240 800 240H860", 1) + layers + route("M1040 240H1200", 3)
     + text("RAED", 68, 188, 150) + text("MOSAED", 68, 334, 150)
     + path("M76 362H190", OR, 8)
     + text("Full-stack developer. Founder & CEO of AMRIX.", 74, 407, 27, "Regular", "#C9C1BA"),
     "Raed Mosaed, full-stack developer, founder and CEO of AMRIX")

def divider(name, title):
    save(name, 1200, 90, frame(1200,90) + text(title, 36, 57, 34) + route("M390 45H760l24 -20h90l24 40h60l24 -20H1140", 2) + node(1146,45), title)
divider("title-work", "Selected work")
divider("title-stack", "Across the stack")
divider("title-now", "On the bench")

# Project art, one motif each, drawn in a 600x230 field
def art(k):
    if k == "amrix":
        pts = [(330,120),(400,55),(455,165),(520,85),(565,185),(380,195)]
        return "".join(route(f"M{pts[a][0]} {pts[a][1]}L{pts[b][0]} {pts[b][1]}", a) for a,b in ((0,1),(0,2),(1,3),(2,3),(2,4),(0,5),(5,2))) + "".join(node(x,y,8,i*.4) for i,(x,y) in enumerate(pts))
    if k == "planora":
        return "".join(f'<circle cx="440" cy="112" r="{r}" fill="none" stroke="{LINE}" stroke-width="2"/>' + path(f"M{440-r} 112a{r} {r} 0 1 1 {r} {r}", OR if i != 1 else WARM, 5, "flow", f'style="animation-delay:-{i}s"') + node(440+r,112,6,i) for i,r in enumerate((34,62,92))) + node(440,112,12)
    if k == "impasto":
        return "".join(path(f"M250 {y}C340 {y-80} 420 {y+50} 570 {y-55}", c, 24, extra=f'opacity="{o}"') for y,c,o in ((105,"#6E0F1C",1),(145,OR,1),(185,WARM,.9))) + path("M262 139C345 72 425 190 558 96", "#FFD6D9", 3, "draw")
    if k == "inkfolio":
        return path("M270 175C340 0 450 240 565 60", INK, 5) + route("M270 175C340 0 450 240 565 60") + path("M270 175L340 0M450 240L565 60", MUTE, 1.5, extra='stroke-dasharray="5 6"') + node(340,12) + node(450,200,6,1) + poly([(565,60),(525,75),(540,105)], OR)
    s, u = "", 34  # cubex: isometric 3x3x3
    for i in range(3):
        for j in range(3):
            for a,b,c,d,col in [((0,0),(1,1),(0,2),(-1,1),OR if (i+j)%2==0 else "#3A2024")]:
                ox, oy = 440+(i-j)*u, 12+(i+j)*u*.5
                s += poly([(ox,oy),(ox+u,oy+u/2),(ox,oy+u),(ox-u,oy+u/2)], col, BG, f'stroke-width="4" class="{"pulse" if (i*j)==1 or i+j==0 else ""}"')
            lx, ly = 338+i*u, 63+i*u*.5+j*u
            s += poly([(lx,ly),(lx+u,ly+u/2),(lx+u,ly+u*1.5),(lx,ly+u)], "#242225", BG, 'stroke-width="4"')
            rx, ry = 440+i*u, 114-i*u*.5+j*u
            s += poly([(rx,ry),(rx+u,ry-u/2),(rx+u,ry+u/2),(rx,ry+u)], "#7A141F" if (i,j)==(1,1) else "#1D1B1E", BG, 'stroke-width="4"')
    return s

import base64, io
from PIL import Image
def shot(k):
    f = ROOT / "assets" / "shots" / f"{k}.png"
    if not f.exists():
        return f'<g transform="translate(-140 45)">{art(k)}</g>' + text("Screenshot coming soon", 186, 300, 20, "Regular", MUTE)
    im = Image.open(f).convert("RGB"); im.thumbnail((1000, 1000)); b = io.BytesIO(); im.save(b, "JPEG", quality=84)
    return f'<image x="6" y="6" width="588" height="328" preserveAspectRatio="xMidYMin slice" clip-path="url(#c)" href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>'
for k, edge in (("planora","#FF5A5F"),("impasto","#E11D2E"),("inkfolio","#B3122A"),("cubex","#FF2E44")):
    save(f"card-{k}", 600, 340, '<defs><clipPath id="c"><rect x="6" y="6" width="588" height="328" rx="16"/></clipPath></defs>' + frame(600,340) + shot(k)
         + f'<rect x="4" y="4" width="592" height="332" rx="18" fill="none" stroke="{edge}" stroke-width="8"/>', k)

rows = [("Interface", "JavaScript  TypeScript  React  Vue  Next.js  Tailwind CSS  Three.js  HTML  CSS"),
        ("Server", "Node.js  Express  Python  PHP  C  C++"),
        ("Data", "MongoDB  PostgreSQL  MySQL  SQLite"),
        ("Delivery", "Git  GitHub  Docker  Cloudflare  Vercel")]
body = frame(1200,520)
for i,(n,items) in enumerate(rows):
    y = 40 + i*125
    body += "".join(slab(92, y+10+j*19, 44, 6, OR if j == i else PANEL, OR if j == i else "#4A4441") for j in (3,2,1,0))
    body += text(n, 180, y+38, 34) + text(items, 180, y+79, 25, "Regular", "#C9C1BA", 970)
    if i < 3: body += route(f"M180 {y+104}H1150", i)
save("stack", 1200, 520, body, "; ".join(f"{n}: {t}" for n,t in rows))

def button(name, label, icon, w):
    save(name, w, 64, f'<rect x="1" y="1" width="{w-2}" height="62" rx="31" fill="{BG}" stroke="{OR}" stroke-width="2"/>' + path(icon, WARM, 2.5) + text(label, 66, 41, 22, "Medium"), label)
button("btn-web", "amrix.org", "M26 32a12 12 0 1 0 24 0a12 12 0 1 0-24 0M26 32h24M38 20c-9 7-9 17 0 24M38 20c9 7 9 17 0 24", 200)
button("btn-github", "Repositories", "M30 24l-8 8 8 8M46 24l8 8-8 8M41 20l-6 24", 240)

GLYPHS = {"R":"11110 10001 10001 11110 10100 10010 10001","A":"01110 10001 10001 11111 10001 10001 10001",
 "E":"11111 10000 10000 11110 10000 10000 11111","D":"11110 10001 10001 10001 10001 10001 11110",
 "M":"10001 11011 10101 10101 10001 10001 10001","O":"01110 10001 10001 10001 10001 10001 01110",
 "S":"01111 10000 10000 01110 00001 00001 11110"}
cols = []
for n, word in enumerate(("RAED", "MOSAED")):
    if n: cols += ["0"*7]*3
    for i, c in enumerate(word):
        if i: cols.append("0"*7)
        cols += ["".join(r[x] for r in GLYPHS[c].split()) for x in range(5)]
left = (66-len(cols))//2; cols = ["0"*7]*left + cols; cols += ["0"*7]*(66-len(cols))
cells = "".join(f'<rect x="{8+x*18}" y="{16+y*18}" width="14" height="14" rx="3" fill="{("#E11D2E","#FF3B4A","#B3122A")[(x+y*2)%3] if v=="1" else "#221A1D"}"' + (f' class="wave" style="animation-delay:-{(66-x)*.05:.2f}s"' if v=="1" else "") + "/>" for x,col in enumerate(cols) for y,v in enumerate(col))
save("footer", 1200, 154, frame(1200,154) + cells, "Raed Mosaed")

# README (plain HTML, so the preview can embed it byte for byte)
def img(n, w="100%", alt=""): return f'<img src="./assets/{n}.svg" width="{w}" alt="{alt or n}">'
def card(n, href, alt, w="49%"): return f'<a href="{href}">{img("card-"+n, w, alt)}</a>'
GH = "https://github.com/raedmosaed0"
SPOTIFY = "https://spotify-recently-played.jeffreyca.workers.dev/svg?user=31hnv2ufcutbgjtdkejxmk4ngpie&count=4&width=380&radius=17&header=0&logo=0&avatar=0&progress=0&username=off&bg_color=101012&artist_color=c9c1ba&meta_color=9c948d&accent_color=e11d2e"
def cell(k, name, href, desc):
    title = f'<a href="{href}"><b>{name}</b></a>' if href else f"<b>{name}</b>"
    pic = img("card-"+k, "100%", name)
    if href: pic = f'<a href="{href}">{pic}</a>'
    return f'<td width="50%" valign="top">{pic}<br>{title}<br>{desc}</td>'
work = ("<table>\n<tr>" + cell("impasto","Impasto POS","https://impasto-pos-system.vercel.app/","Restaurant POS and management system for IMPASTO.")
  + cell("cubex","CUBEX",GH+"/Rubik-s-Cube-Solver","3×3 Rubik’s Cube solver, scanner, trainer and timer.") + "</tr>\n<tr>"
  + cell("inkfolio","Inkfolio","https://inkfolio-dev.vercel.app/","Hand-drawn developer portfolio in HTML, CSS and JavaScript.")
  + cell("planora","Planora","","[ADD DESCRIPTION AND LINK]") + "</tr>\n</table>")
readme = f'''<p align="center">{img("hero", alt="Raed Mosaed, full-stack developer, founder and CEO of AMRIX")}</p>

<p align="center">I turn ideas into working digital products, from interfaces to backends.<br>I run <a href="https://amrix.org"><b>AMRIX</b></a>, a web development company based in Egypt.</p>

<p align="center"><a href="https://amrix.org">{img("btn-web", "160", "AMRIX website")}</a> <a href="{GH}?tab=repositories">{img("btn-github", "192", "My repositories")}</a></p>

<!-- PLACEHOLDER: add social links here, e.g. <a href="YOUR_LINKEDIN_URL">LinkedIn</a> · <a href="mailto:YOUR_EMAIL">Email</a> -->

<p>{img("title-work", alt="Selected work")}</p>

{work}

<p>{img("title-stack", alt="Across the stack")}</p>
<p>{img("stack", alt="Technologies by layer")}</p>
<details><summary>Read the stack as text</summary>
<ul>{"".join(f"<li><b>{n}:</b> {', '.join(t.split('  '))}</li>" for n,t in rows)}</ul>
</details>

<p>{img("title-now", alt="On the bench")}</p>
<p align="center">Sharpening my engineering skills and building projects that solve real problems.<br>
Web applications, APIs and integrations, automation bots, and SaaS products.<br>
<a href="{GH}">See my GitHub activity</a></p>

<!-- OPTIONAL: Spotify. Delete from here to END SPOTIFY to remove it. -->
<p align="center"><img src="{SPOTIFY.replace("&", "&amp;")}" width="380" alt="Spotify recently played"></p>
<!-- END SPOTIFY -->

<p>{img("footer", alt="Raed Mosaed")}</p>
'''
(ROOT/"README.md").write_text(readme)

(ROOT/"preview.html").write_text('''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Profile README preview</title>
<style>body{margin:0;background:#0d1117;color:#e6edf3;font:16px/1.5 -apple-system,Segoe UI,Helvetica,Arial,sans-serif}
body.light{background:#fff;color:#1f2328}nav,main{max-width:894px;margin:16px auto;box-sizing:border-box}
nav{display:flex;gap:8px;flex-wrap:wrap;padding:0 8px}button{padding:6px 14px;border:1px solid #888;border-radius:6px;background:none;color:inherit;cursor:pointer}
main{border:1px solid #8886;border-radius:6px;padding:24px;transition:max-width .3s}main.phone{max-width:390px;padding:12px}
img{max-width:100%;height:auto;vertical-align:middle}a{color:#4493f8}a img{transition:transform .2s}a img:hover{transform:translateY(-3px)}p{margin:0 0 16px}table{border-collapse:collapse;margin:0 0 16px}td{border:1px solid #8886;padding:12px}</style>
<nav><button onclick="document.body.classList.toggle('light')">Light or dark</button><button onclick="document.querySelector('main').classList.toggle('phone')">Phone width</button><button id="m">Toggle motion</button></nav>
<main><small>raedmosaed0 / README.md</small>
''' + readme + '''</main><script>let still=false;document.getElementById('m').onclick=()=>{still=!still;document.querySelectorAll('img[src^="./assets/"]').forEach(i=>i.setAttribute('src',i.getAttribute('src').replace(still?'assets/':'assets/static/',still?'assets/static/':'assets/')))}</script>''')
