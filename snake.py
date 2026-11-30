"""Our own snake: reads your public contribution calendar and writes assets/snake.svg.
Usage:  python snake.py kamalesh1145
"""
import re, sys, urllib.request, datetime

USER = sys.argv[1] if len(sys.argv) > 1 else "kamalesh1145"
OUT = "assets/snake.svg"
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"
BG, BORDER, EMPTY = "#0a0f1f", "#1f2a52", "#161b2e"
LEVELS = {1: "#0e4429", 2: "#006d32", 3: "#26a641", 4: "#39d353"}
CELL, GAP = 12, 3
STEP = CELL + GAP

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

cells = {}
for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
    d = re.search(r'data-date="([\d-]+)"', td)
    pos = re.search(r'contribution-day-component-(\d+)-(\d+)', td)
    lvl = re.search(r'data-level="(\d)"', td)
    if d and pos and lvl:
        cells[(int(pos.group(2)), int(pos.group(1)))] = (d.group(1), int(lvl.group(1)))
if not cells:
    sys.exit("no contribution data found")
m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
total = m.group(1) if m else str(sum(1 for v in cells.values() if v[1] > 0))

cols = max(c for c, _ in cells) + 1
W = 1000
gx = (W - cols * STEP + GAP) / 2
gy = 52
H = gy + 7 * STEP + 50

def center(c, r): return gx + c * STEP + CELL / 2, gy + r * STEP + CELL / 2

# serpentine path through every grid position
order = []
for c in range(cols):
    rows = range(7) if c % 2 == 0 else range(6, -1, -1)
    order += [(c, r) for r in rows]
N = len(order)
D = 40.0           # seconds to sweep the whole grid
T = D + 4.0        # cycle incl. pause
idx = {p: i for i, p in enumerate(order)}
def t_at(i): return i / (N - 1) * D

pts = [center(c, r) for c, r in order]
path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

b = f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
# month labels (skip one that would crowd the previous label)
last_month, last_col = None, -99
for c in range(cols):
    first = next(((c, r) for r in range(7) if (c, r) in cells), None)
    if not first:
        continue
    mo = datetime.date.fromisoformat(cells[first][0]).strftime("%b")
    if mo != last_month:
        if c - last_col >= 3:
            b += f'<text x="{gx + c*STEP:.1f}" y="{gy-10}" font-family="{FONT}" font-size="11" fill="#6b789f">{mo}</text>'
            last_col = c
        last_month = mo
# cells
for (c, r), (date, lvl) in sorted(cells.items()):
    x, y = gx + c * STEP, gy + r * STEP
    fill = LEVELS.get(lvl, EMPTY)
    anim = ""
    if lvl > 0:
        a = t_at(idx[(c, r)]) / T
        bb = min(a + 0.15 / T, 0.999)
        anim = f'<animate attributeName="fill" values="{fill};{fill};{EMPTY};{EMPTY}" keyTimes="0;{a:.4f};{bb:.4f};1" dur="{T}s" repeatCount="indefinite"/>'
    b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="3" fill="{fill}">{anim}</rect>'
# snake: head + body, each trailing one cell behind
seg_time = D / (N - 1)
x0, y0 = pts[0]
for k in range(7, -1, -1):
    dk = k * seg_time
    k1, k2 = dk / T, (dk + D) / T
    size = CELL - 1 if k == 0 else CELL - 2 - k * 0.4
    col = "#00e5ff" if k == 0 else "#22c55e"
    op = 1 if k == 0 else max(0.35, 1 - k * 0.09)
    b += (f'<rect x="{-size/2:.1f}" y="{-size/2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="3" fill="{col}" opacity="{op:.2f}">'
          f'<animateMotion path="{path}" dur="{T}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;{k1:.5f};{k2:.5f};1"/></rect>')
# footer
fy = gy + 7 * STEP + 28
b += f'<text x="{gx:.1f}" y="{fy}" font-family="{FONT}" font-size="12" fill="#6b789f">{total} contributions in the last year</text>'
lx = gx + cols * STEP - GAP - 5 * STEP - 70
b += f'<text x="{lx:.1f}" y="{fy}" font-family="{FONT}" font-size="12" fill="#6b789f">less</text>'
for i, colr in enumerate([EMPTY] + list(LEVELS.values())):
    b += f'<rect x="{lx + 36 + i*STEP:.1f}" y="{fy-10}" width="{CELL}" height="{CELL}" rx="3" fill="{colr}"/>'
b += f'<text x="{lx + 40 + 5*STEP:.1f}" y="{fy}" font-family="{FONT}" font-size="12" fill="#6b789f">more</text>'

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="Snake eating {USER}\'s contribution graph">{b}</svg>')
open(OUT, "w", encoding="utf-8").write(svg)
print(f"wrote {OUT}: {len(cells)} days, {sum(1 for v in cells.values() if v[1]>0)} active, total {total}")
