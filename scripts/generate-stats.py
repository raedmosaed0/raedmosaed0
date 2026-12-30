"""Builds assets/stats.svg from the public contribution calendar (last year). Standard library only."""
import datetime, json, os, pathlib, re, urllib.request

USER = "raedmosaed0"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets/stats.svg"

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                             headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": USER})
html = urllib.request.urlopen(req, timeout=30).read().decode()

dates = {}
for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
    dates[re.search(r' id="([^"]+)"', tag)[1]] = re.search(r'data-date="([^"]+)"', tag)[1]
days = {}
for key, label in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', html):
    if key in dates:
        n = re.match(r"([\d,]+) contribution", label.strip())
        days[dates[key]] = int(n[1].replace(",", "")) if n else 0
if len(days) < 300:
    raise SystemExit("Contribution calendar not recognised; keeping the old stats.svg")

counts = [days[d] for d in sorted(days)]
longest = run = 0
for n in counts:
    run = run + 1 if n else 0
    longest = max(longest, run)
current = 0
for n in reversed(counts if counts[-1] else counts[:-1]):  # today may still be empty
    if not n:
        break
    current += 1

def get(url, api=True):
    headers = {"User-Agent": USER}
    if api and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30).read().decode()

def count(kind, query=""):
    return json.loads(get(f"https://api.github.com/search/{kind}?q=author:{USER}{query}&per_page=1"))["total_count"]

repos = get(f"https://github.com/{USER}?tab=repositories", api=False)
stars = sum(int(n.replace(",", "")) for n in re.findall(
    rf'href="/{USER}/[^"/]+/stargazers"[^>]*>(?:\s|<svg.*?</svg>)*([\d,]+)', repos, re.S))

dates_sorted = sorted(days)
total = sum(counts)

def span(first, length):
    if not length:
        return "-"
    a, b = (datetime.date.fromisoformat(dates_sorted[i]) for i in (first, first + length - 1))
    return f"{a:%b} {a.day} - {b:%b} {b.day}"

last = len(counts) - 1 if counts[-1] else len(counts) - 2
current_span = span(last - current + 1, current)
run = longest_start = 0
for i, n in enumerate(counts):
    run = run + 1 if n else 0
    if run == longest:
        longest_start = i - run + 1
        break

RED, TXT, MUTE = "#EF3434", "#F5F5F5", "#929292"
def t(x, y, s, size=18, fill=TXT, weight=400, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'

HEAD = 84  # heading and both cards share one panel, like Featured projects, so GitHub cannot separate them

def panel(x):
    return f'<rect x="{x}" y="0" width="572" height="258" rx="14" fill="#17171A"/>'

star = '<path d="M8 .5l2.3 4.8 5.2.7-3.8 3.6.9 5.2L8 12.3l-4.6 2.5.9-5.2L.5 6l5.2-.7z"/>'
commit = '<path d="M0 8h4M12 8h4" /><circle cx="8" cy="8" r="4"/>'
pr = '<circle cx="3" cy="3" r="2"/><circle cx="3" cy="13" r="2"/><circle cx="13" cy="13" r="2"/><path d="M3 5v6M13 11V6a3 3 0 0 0-3-3H8"/>'
issue = '<circle cx="8" cy="8" r="7"/><circle cx="8" cy="8" r="1"/>'
repo = '<path d="M2 14V2h12v12H4a2 2 0 0 1 0-4h10"/>'

left = panel(0) + t(30, 46, "Raed Mosaed\u2019s GitHub Stats", 23, RED, 700, "start")
rows = [(star, "Total Stars", stars), (commit, "Total Commits", count("commits")),
        (pr, "Total PRs", count("issues", "+type:pr")), (issue, "Total Issues", count("issues", "+type:issue")),
        (repo, "Contributions this year", total)]
for i, (icon, label, value) in enumerate(rows):
    y = 88 + i * 36
    left += (f'<g transform="translate(30 {y - 14})" fill="none" stroke="{RED}" stroke-width="1.6" stroke-linejoin="round">{icon}</g>'
             + t(60, y, label + ":", 18, TXT, 600, "start") + t(330, y, f"{value:,}", 18, TXT, 700, "start"))
logo = "".join(re.findall(r"<path[^>]*/>", (OUT.parent / "tech-icons/27-github.svg").read_text())).replace("#EF3434", TXT)
left += (f'<circle cx="486" cy="142" r="58" fill="none" stroke="{RED}" stroke-width="8"/>'
         f'<g transform="translate(450 106) scale(3)" fill="{TXT}">{logo}</g>')

# current streak flame: the tongues change shape (SVG animation, so it runs on GitHub), with a soft glow
def flame(shapes, fill, dur):
    values = ";".join(shapes + shapes[:1])
    ease = ";".join([".4 0 .6 1"] * len(shapes))
    times = ";".join(f"{i / len(shapes):.3f}".rstrip("0").rstrip(".") for i in range(len(shapes) + 1))
    return (f'<path fill="url(#{fill})" d="{shapes[0]}"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{times}" keySplines="{ease}" values="{values}"/></path>')

def tongue(lx, ly, tx, ty, sway):
    """One flame outline: (lx, ly) is the side tongue, (tx, ty) the main tip. The base stays still."""
    return (f"M0 0C-13 0 -20 -8 -19 -18C-18 -27 {lx - 2} {ly + 9} {lx} {ly}C{lx + 4} {ly + 3} -6 -29 -5 -25"
            f"C-5 -35 {tx + sway} {ty + 12} {tx} {ty}C{tx + 4} {ty + 13} 20 -31 19 -17C19 -6 11 0 0 0Z")

OUTER = [tongue(-13, -38, 2, -52, -5), tongue(-16, -34, -4, -48, 7), tongue(-11, -41, 6, -55, -9), tongue(-15, -36, -1, -50, 4)]
MIDDLE = ["M0 -2C-8 -2 -12 -8 -11 -14C-10 -22 -2 -24 1 -35C5 -27 12 -22 11 -13C11 -6 7 -2 0 -2Z",
          "M0 -2C-8 -2 -12 -8 -11 -14C-10 -21 -5 -25 -4 -31C3 -26 11 -20 11 -13C11 -6 7 -2 0 -2Z",
          "M0 -2C-8 -2 -12 -8 -11 -14C-10 -23 1 -27 4 -38C6 -29 13 -23 11 -13C11 -6 7 -2 0 -2Z"]
CORE = ["M0 -3C-4 -3 -6 -6 -6 -9C-6 -13 -1 -15 0 -21C3 -16 6 -13 6 -9C6 -6 4 -3 0 -3Z",
        "M0 -3C-4 -3 -6 -6 -6 -9C-6 -12 -3 -15 -3 -19C2 -16 6 -13 6 -9C6 -6 4 -3 0 -3Z",
        "M0 -3C-4 -3 -6 -6 -6 -9C-6 -14 1 -17 2 -23C3 -18 7 -13 6 -9C6 -6 4 -3 0 -3Z"]

def grad(name, bottom, top):
    return f'<linearGradient id="{name}" x1="0" y1="1" x2="0" y2="0"><stop stop-color="{bottom}"/><stop offset="1" stop-color="{top}"/></linearGradient>'

FLAME = ('<defs>' + grad("g1", "#FF5A1F", "#E5202E") + grad("g2", "#FFC531", "#FF6A1A") + grad("g3", "#FFFBE6", "#FFD84A")
         + '<radialGradient id="glow"><stop stop-color="#FF6A1A" stop-opacity=".55"/><stop offset="1" stop-color="#FF6A1A" stop-opacity="0"/></radialGradient></defs>'
         '<g transform="translate(904 67)">'
         '<circle cy="-20" r="36" fill="url(#glow)"><animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values=".6;1;.6"/></circle>'
         + flame(OUTER, "g1", 1.5) + flame(MIDDLE, "g2", 1.1) + flame(CORE, "g3", 0.8) + '</g>')

if not current:  # streak broken: the flame goes out (grey, no glow, no movement) until a new streak starts
    FLAME = ('<g transform="translate(904 67)">'
             + "".join(f'<path fill="{fill}" d="{shape}"/>' for shape, fill in
                       ((OUTER[0], "#4A4A4F"), (MIDDLE[0], "#66666C"), (CORE[0], "#85858B"))) + '</g>')

ACCENT = RED if current else "#66666C"  # ring and label turn grey with the flame
right = panel(600)
for x, value, label, sub in ((707, total, "Total Contributions", "Last 12 months"),
                             (1101, longest, "Longest Streak", span(longest_start, longest))):
    right += t(x, 112, f"{value:,}", 36, TXT, 700) + t(x, 154, label, 17) + t(x, 188, sub, 14, MUTE)
right += ('<rect x="805" y="45" width="1" height="170" fill="#292929"/><rect x="1003" y="45" width="1" height="170" fill="#292929"/>'
          f'<circle cx="904" cy="102" r="50" fill="none" stroke="{ACCENT}" stroke-width="6"/>'
          '<ellipse cx="904" cy="50" rx="24" ry="22" fill="#17171A"/>'
          + FLAME
          + t(904, 115, current, 36, TXT, 700) + t(904, 188, "Current Streak", 17, ACCENT, 700)
          + t(904, 214, current_span, 14, MUTE))

# same size and position as the "Featured projects" heading
title = (OUT.parent / "title-stats.svg").read_text(encoding="utf-8")
title = title[title.index('<rect x='):title.rindex("</svg>")]
H = HEAD + 258 + 14
OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{H}" viewBox="0 0 1200 {H}" '
               'font-family="Segoe UI,Helvetica,Arial,sans-serif">'
               f'<rect x="1" y="1" width="1198" height="{H - 2}" rx="18" fill="#0D0D0F" stroke="#292929" stroke-width="2"/>'
               f'<g transform="translate(0.3 -11.6) scale(1.321)">{title}</g>'
               f'<g transform="translate(14 {HEAD})">{left}{right}</g></svg>', encoding="utf-8")
print(rows and [(r[1], r[2]) for r in rows], total, current, longest)
