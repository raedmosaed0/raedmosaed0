"""Builds assets/stats.svg from the public contribution calendar (last year). Standard library only."""
import datetime, pathlib, re, urllib.request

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

items = [(sum(counts), "Contributions"), (sum(map(bool, counts)), "Active days"),
         (current, "Current streak"), (longest, "Longest streak")]
body = "".join(
    f'<text x="{150 + i * 300}" y="98" font-size="56" font-weight="700" fill="{"#EF3434" if i == 2 else "#F5F5F5"}">{v}</text>'
    f'<text x="{150 + i * 300}" y="138" font-size="22" fill="#929292">{label}</text>'
    for i, (v, label) in enumerate(items))
updated = datetime.date.today().isoformat()
OUT.write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200" '
    'font-family="Segoe UI,Helvetica,Arial,sans-serif" text-anchor="middle">'
    '<rect x="1" y="1" width="1198" height="198" rx="18" fill="#0D0D0F" stroke="#292929" stroke-width="2"/>'
    f'{body}<text x="600" y="180" font-size="15" fill="#929292">Last 12 months, updated {updated}</text></svg>',
    encoding="utf-8")
print(items)
