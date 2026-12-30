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

def panel(x):
    return f'<rect x="{x}" y="1" width="590" height="258" rx="8" fill="#0D0D0F" stroke="#292929" stroke-width="2"/>'

star = '<path d="M8 .5l2.3 4.8 5.2.7-3.8 3.6.9 5.2L8 12.3l-4.6 2.5.9-5.2L.5 6l5.2-.7z"/>'
commit = '<path d="M0 8h4M12 8h4" /><circle cx="8" cy="8" r="4"/>'
pr = '<circle cx="3" cy="3" r="2"/><circle cx="3" cy="13" r="2"/><circle cx="13" cy="13" r="2"/><path d="M3 5v6M13 11V6a3 3 0 0 0-3-3H8"/>'
issue = '<circle cx="8" cy="8" r="7"/><circle cx="8" cy="8" r="1"/>'
repo = '<path d="M2 14V2h12v12H4a2 2 0 0 1 0-4h10"/>'

left = panel(1) + t(30, 46, "Raed Mosaed\u2019s GitHub Stats", 23, RED, 700, "start")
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

right = panel(609)
for x, value, label, sub in ((707, total, "Total Contributions", "Last 12 months"),
                             (1101, longest, "Longest Streak", span(longest_start, longest))):
    right += t(x, 112, f"{value:,}", 36, TXT, 700) + t(x, 154, label, 17) + t(x, 188, sub, 14, MUTE)
right += ('<rect x="805" y="45" width="1" height="170" fill="#292929"/><rect x="1003" y="45" width="1" height="170" fill="#292929"/>'
          f'<circle cx="904" cy="102" r="50" fill="none" stroke="{RED}" stroke-width="6"/>'
          '<ellipse cx="904" cy="52" rx="17" ry="17" fill="#0D0D0F"/>'
          f'<path transform="translate(893 34)" fill="{RED}" d="M12 0c1 7 11 10 11 20a12 12 0 0 1-23 1c0-6 3-9 6-11 0 4 2 6 4 6 3-4-1-9 2-16z"/>'
          + t(904, 115, current, 36, TXT, 700) + t(904, 188, "Current Streak", 17, RED, 700)
          + t(904, 214, current_span, 14, MUTE))

OUT.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" '
               f'font-family="Segoe UI,Helvetica,Arial,sans-serif">{left}{right}</svg>', encoding="utf-8")
print(rows and [(r[1], r[2]) for r in rows], total, current, longest)
