"""Generates the terminal-style animated SVGs for the profile README.
Edit the data blocks below, then run:  python build_assets.py
"""
import html

FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', 'Courier New', monospace"
BG, BAR, BORDER = "#0a0f1f", "#121a33", "#1f2a52"
COL = dict(g="#22c55e", b="#60a5fa", c="#00e5ff", v="#a78bfa", a="#f59e0b",
           w="#e6ebff", d="#6b789f", t="#4b5578", r="#ef4444", y="#facc15")
LH, X0, FS = 22, 28, 14
PORTFOLIO = "https://kamaleshayyappan1145.web.app/"

def esc(s): return html.escape(s, quote=False)
def S(text, col="w", bold=False): return (text, col, bold)
PROMPT = [S("kamalesh", "g", True), S("@", "w"), S("pravartak", "c", True), S(":", "w"), S("~", "b"), S("$ ", "w")]

def tspans(spans):
    out = ""
    for text, col, bold in spans:
        wt = ' font-weight="700"' if bold else ""
        out += f'<tspan fill="{COL[col]}"{wt}>{esc(text)}</tspan>'
    return out

def fade(t, T):
    a = t / T; b = min((t + 0.02) / T, 0.999)
    return f'<animate attributeName="{{attr}}" values="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1" dur="{T:.2f}s" repeatCount="indefinite"/>'

def term(fname, title, lines, hold=6.0, slim=False, aria="terminal", w=1000):
    top = 0 if slim else 40
    pad = 12 if slim else 18
    h = top + pad + len(lines) * LH + pad
    last = 0
    for l in lines:
        last = max(last, l["t"] + (0.2 + 0.06 * len(l["cmd"]) if "cmd" in l else 0))
    T = last + hold
    b = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
    if not slim:
        b += f'<path d="M1 13a12 12 0 0 1 12-12h{w-26}a12 12 0 0 1 12 12v27H1z" fill="{BAR}"/>'
        b += f'<line x1="1" y1="40" x2="{w-1}" y2="40" stroke="{BORDER}" stroke-width="1"/>'
        for i, c in enumerate(["#ef4444", "#facc15", "#22c55e"]):
            b += f'<circle cx="{24+i*20}" cy="20" r="6" fill="{c}"/>'
        b += f'<text x="{w/2}" y="25" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{COL["d"]}">{esc(title)}</text>'
        b += (f'<rect x="2" y="42" width="{w-4}" height="56" fill="url(#scan)" opacity=".35">'
              f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {max(h-100,10)};0 0" dur="9s" repeatCount="indefinite"/></rect>')
    for i, l in enumerate(lines):
        y = top + pad + i * LH + 15
        t = l["t"]
        g = f'<g opacity="0">{fade(t, T).format(attr="opacity")}'
        if "cmd" in l:
            txt = f'<text x="{X0}" y="{y}" font-family="{FONT}" font-size="{FS}" xml:space="preserve" style="white-space:pre">{tspans(PROMPT)}'
            for k, ch in enumerate(l["cmd"]):
                ct = t + 0.2 + k * 0.06
                txt += f'<tspan fill="{COL["w"]}" fill-opacity="0">{fade(ct, T).format(attr="fill-opacity")}{esc(ch)}</tspan>'
            txt += "</text>"
            g += txt
        elif l.get("cursor"):
            g += (f'<text x="{X0}" y="{y}" font-family="{FONT}" font-size="{FS}" xml:space="preserve" style="white-space:pre">{tspans(PROMPT)}'
                  f'<tspan fill="{COL["c"]}">&#9608;<animate attributeName="fill-opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>')
        else:
            for x, spans in l["segs"]:
                g += f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{FS}" xml:space="preserve" style="white-space:pre">{tspans(spans)}</text>'
        b += g + "</g>"
    defs = (f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{COL["c"]}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{COL["c"]}" stop-opacity=".07"/><stop offset="1" stop-color="{COL["c"]}" stop-opacity="0"/></linearGradient>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(aria)}">'
           f'<defs>{defs}</defs>{b}</svg>')
    open(f"assets/{fname}", "w", encoding="utf-8").write(svg)

def out(t, *spans, x=X0): return {"t": t, "segs": [(x, list(spans))]}
def cmd(t, c): return {"t": t, "cmd": c}
def blank(t): return {"t": t, "segs": [(X0, [S(" ")])]}

# ---------------- ABOUT (whoami + neofetch) ----------------
def about():
    logo = ["    .--------.   ", "   (  ======  )  ", "    `--------'   ", "    |        |   ", "    |  ETL   |   ",
            "    |        |   ", "    .--------.   ", "   (  ======  )  ", "    `--------'   "]
    logo_col = ["c", "c", "c", "v", "v", "v", "c", "c", "c"]
    info = [
        [S("kamalesh", "g", True), S("@", "w"), S("pravartak", "c", True)],
        [S("-------------------", "t")],
        [S("role     ", "c", True), S("Data Engineer, Automation Specialist")],
        [S("org      ", "c", True), S("IITM Pravartak Technologies Foundation")],
        [S("base     ", "c", True), S("Chennai, India")],
        [S("edu      ", "c", True), S("B.Tech IT, Rajalakshmi Engineering College")],
        [S("shell    ", "c", True), S("bash, python")],
        [S("stack    ", "c", True), S("n8n, Playwright, BigQuery, Docker")],
        [S("homelab  ", "c", True), S("TrueNAS, Docker, Rclone")],
        [S("status   ", "c", True), S("\u25cf ", "g"), S("open for work", "g")],
        [S("\u2588\u2588\u2588", "r"), S("\u2588\u2588\u2588", "a"), S("\u2588\u2588\u2588", "g"), S("\u2588\u2588\u2588", "c"), S("\u2588\u2588\u2588", "b"), S("\u2588\u2588\u2588", "v")],
    ]
    lines = [cmd(0.4, "whoami"),
             out(1.5, S("kamalesh \u2014 data engineer & automation specialist", "w")),
             blank(1.6),
             cmd(2.2, "neofetch")]
    t = 3.3
    for i in range(11):
        segs = []
        if i < len(logo): segs.append((X0, [S(logo[i], logo_col[i], True)]))
        segs.append((300, info[i]))
        lines.append({"t": t + i * 0.14, "segs": segs})
    t2 = t + 11 * 0.14 + 0.4
    lines += [blank(t2), cmd(t2 + 0.3, "cat mission.txt"),
              out(t2 + 1.9, S("building workflows that scale.", "a")),
              blank(t2 + 2.0), {"t": t2 + 2.3, "cursor": True}]
    term("terminal-about.svg", "kamalesh@pravartak: ~", lines, aria="Terminal showing whoami and neofetch for Kamalesh")

# ---------------- SKILLS (tree) ----------------
TREE = [
    ("automation", [("n8n", "workflow engine, RPA"), ("Claude", "AI assistant"), ("Postman", "API testing"), ("Webhooks + CRON", "event-driven runs")]),
    ("web-scraping", [("Playwright", ""), ("Selenium", ""), ("Puppeteer", ""), ("Scrapling", "stealth crawling"), ("Lightpanda", "headless browser")]),
    ("devops-infra", [("Docker", ""), ("Linux", ""), ("GitHub Actions", "CI/CD"), ("Rclone", "automated backups"), ("TrueNAS", "homelab NAS")]),
    ("data-processing", [("BigQuery", "cloud warehouse"), ("PostgreSQL", ""), ("Pandas", ""), ("NumPy", ""), ("ETL pipelines", "")]),
    ("languages", [("Python", ""), ("Shell Script", "")]),
]
def skills():
    lines = [cmd(0.4, "tree ~/skills"), out(1.5, S("~/skills", "b", True))]
    t = 1.65
    files = 0
    for gi, (grp, items) in enumerate(TREE):
        last_g = gi == len(TREE) - 1
        lines.append(out(t, S("\u2514\u2500\u2500 " if last_g else "\u251c\u2500\u2500 ", "t"), S(grp + "/", "c", True))); t += 0.13
        for ii, (name, note) in enumerate(items):
            last_i = ii == len(items) - 1
            trunk = "    " if last_g else "\u2502   "
            branch = "\u2514\u2500\u2500 " if last_i else "\u251c\u2500\u2500 "
            spans = [S(trunk + branch, "t"), S(name.ljust(18), "w")]
            if note: spans.append(S("# " + note, "d"))
            lines.append(out(t, *spans)); t += 0.13; files += 1
    lines += [blank(t), out(t + 0.1, S(f"{len(TREE)} directories, {files} files", "d")), blank(t + 0.2), {"t": t + 0.5, "cursor": True}]
    term("terminal-skills.svg", "kamalesh@pravartak: ~/skills", lines, aria="Skills shown as a tree: automation, web scraping, devops, data processing, languages")

# ---------------- COMMAND HEADERS ----------------
def header(fname, command, note, aria):
    lines = [cmd(0.3, command), out(0.3 + 0.2 + 0.06 * len(command) + 0.3, S("# " + note, "d"))]
    term(fname, "", lines, hold=7, slim=True, aria=aria)

# ---------------- PORTFOLIO CTA ----------------
def cta():
    c = "open kamaleshayyappan1145.web.app"
    lines = [cmd(0.3, c), out(2.8, S("-> projects, skills, contact: everything lives here", "g")), {"t": 3.2, "cursor": True}]
    term("cta-portfolio.svg", "", lines, hold=6, slim=True, aria="Open Kamalesh's portfolio website")

# ---------------- FOOTER ----------------
def footer():
    lines = [cmd(0.4, "exit"), out(1.4, S("logout", "w")),
             out(1.8, S("[process completed] thanks for stopping by.", "d")),
             out(2.2, S("portfolio: ", "d"), S("kamaleshayyappan1145.web.app", "c", True))]
    term("terminal-footer.svg", "kamalesh@pravartak: ~", lines, hold=6, aria="Terminal exit message")

about(); skills(); cta(); footer()
header("cmd-streak.svg", "gh streak --user kamalesh1145", "current and longest contribution streaks", "Streak section")
header("cmd-3d.svg", "git log --graph --3d --since=1.year", "isometric view of contributions in the last year", "3D contributions section")
header("cmd-snake.svg", "./snake --eat contributions", "the snake eats the contribution graph", "Snake section")
header("cmd-pacman.svg", "pacman --play contributions", "pac-man eats the contribution graph", "Pac-Man section")
print("ok")
