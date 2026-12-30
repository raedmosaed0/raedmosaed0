"""Builds assets/activity.svg: the contribution grid that turns into a name and back, forever."""
import datetime, math, pathlib, random, re, urllib.request

USER = "raedmosaed0"
NAME = "RAED MOSAED"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets/activity.svg"
EMPTY = "#1F1F23"
LEVELS = ["#5C1D1D", "#8F2626", "#C22D2D", "#EF3434"]  # less -> more activity
INK = "#EF3434"  # name colour

# 7 rows per letter; only the letters in NAME are needed, add more here if you change it
FONT = {
    "R": "###. #..# #..# ###. #.#. #..# #..#", "A": ".##. #..# #..# #### #..# #..# #..#",
    "E": "#### #... #... ###. #... #... ####", "D": "###. #..# #..# #..# #..# #..# ###.",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#", "O": ".##. #..# #..# #..# #..# #..# .##.",
    "S": ".### #... #... .##. ...# ...# ###.", " ": ". . . . . . .",
}

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                             headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": USER})
html = urllib.request.urlopen(req, timeout=30).read().decode()
days = {}
for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
    date = datetime.date.fromisoformat(re.search(r'data-date="([^"]+)"', tag)[1])
    days[date] = int(re.search(r'data-level="(\d)"', tag)[1])
if len(days) < 300:
    raise SystemExit("Contribution calendar not recognised; keeping the old activity.svg")

first = min(days)
first -= datetime.timedelta(days=(first.weekday() + 1) % 7)  # back to Sunday
cells = {divmod((d - first).days, 7): level for d, level in days.items()}
cols = max(c for c, _ in cells) + 1

rows = [""] * 7
for i, ch in enumerate(NAME):
    for r, line in enumerate(FONT[ch].split()):
        rows[r] += ("." if i else "") + line
width = len(rows[0])
if width > cols:
    raise SystemExit("NAME is too long for the grid")
left = (cols - width) // 2
name = {(left + c, r) for r in range(7) for c, ch in enumerate(rows[r]) if ch == "#"}

STEP, SIZE, PAD = 22, 17, 24
W, H = PAD * 2 + cols * STEP - (STEP - SIZE), PAD * 2 + 7 * STEP - (STEP - SIZE)

def rect(c, r, fill):
    return f'<rect x="{PAD + c * STEP}" y="{PAD + r * STEP}" width="{SIZE}" height="{SIZE}" rx="4" fill="{fill}"/>'

base = "".join(rect(c, r, EMPTY) for c, r in sorted(cells))

# Every moving square is one activity day AND one name pixel. When one side has more squares,
# some share a spot on the other side, so they split apart / merge while flying.
act = sorted(k for k, level in cells.items() if level) or sorted(name)
txt = sorted(name)
count = max(len(act), len(txt))
T = 15  # seconds per loop: name 6s, fly 3s, activity 3s, fly back 3s
FLY, SPREAD, STEPS = 1.8, 1.2, 16  # one square's flight, left-to-right delay, smoothness
random.seed(1)  # same scatter on every rebuild

def pct(seconds):
    return f"{seconds / T * 100:.2f}%"

def at(x, y, angle=0):
    return f"transform:translate({x:.0f}px,{y:.0f}px) rotate({angle}deg)"

css, squares = "", ""
for i in range(count):
    a, n = act[i * len(act) // count], txt[i * len(txt) // count]
    start = [PAD + v * STEP for v in n]  # name position
    end = [PAD + v * STEP for v in a]    # activity position
    color = LEVELS[cells[a] - 1] if cells.get(a) else INK
    lag = (a[0] + n[0]) / 2 / cols + random.uniform(-.05, .05)  # left side leaves first
    lag = min(max(lag, 0), 1) * SPREAD

    def flight(begin, p0, p1, c0, c1):
        """Keyframes along one gentle curve: slow start, slow landing, no stop in the middle."""
        bend = (min(max((p0[0] + p1[0]) / 2 + random.uniform(-70, 70), PAD), W - PAD - SIZE),
                random.uniform(PAD, H - PAD - SIZE))
        turn = random.randint(-45, 45)
        frames = ""
        for k in range(STEPS + 1):
            u = k / STEPS
            e = u * u * u * (u * (6 * u - 15) + 10)  # smootherstep
            x, y = ((1 - e) ** 2 * p0[j] + 2 * (1 - e) * e * bend[j] + e * e * p1[j] for j in (0, 1))
            wave = math.sin(math.pi * e)
            rgb = "".join(f"{round(int(c0[j:j + 2], 16) * (1 - e) + int(c1[j:j + 2], 16) * e):02x}" for j in (1, 3, 5))
            frames += (f"{pct(begin + u * FLY)}{{transform:translate({x:.1f}px,{y:.1f}px) rotate({turn * wave:.1f}deg);"
                       f"fill:#{rgb};opacity:{1 - .25 * wave:.2f}}}")
        return frames

    home = f"transform:translate({start[0]}px,{start[1]}px) rotate(0deg);fill:{INK};opacity:1"
    css += (f"@keyframes p{i}{{0%{{{home}}}{flight(6 + lag, start, end, INK, color)}"
            f"{flight(12 + lag, end, start, color, INK)}100%{{{home}}}}}#p{i}{{animation-name:p{i}}}")
    squares += f'<rect id="p{i}" class="p" width="{SIZE}" height="{SIZE}" rx="4"/>'

style = (f"<style>.p{{animation:{T}s linear infinite both;transform-box:fill-box;transform-origin:center}}"
         f"{css}</style>")
OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{style}'
               f'<rect width="{W}" height="{H}" rx="14" fill="#0D0D0F"/>{base}{squares}</svg>', encoding="utf-8")
print(count, "moving squares,", len(act), "active days")
