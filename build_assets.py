"""Generates btop++ telemetry SVGs for the kamalesh1145 GitHub profile README.
Pulls ONLY public, non-fork repositories from the GitHub API.
Run locally: python build_assets.py
"""
import html
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone

USERNAME = "kamalesh1145"
OUT_DIR = "assets"
os.makedirs(OUT_DIR, exist_ok=True)

# btop++ GitHub Dark palette
BG = "#0D1117"
PANEL = "#11161F"
BORDER = "#21262D"
CYAN = "#00E5FF"
GREEN = "#3FB950"
AMBER = "#F59E0B"
BLUE = "#60A5FA"
VIOLET = "#A78BFA"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
DIM = "#484F58"
FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'DejaVu Sans Mono', monospace"

# Profile telemetry (from your terminal setup)
PROFILE = {
    "handle": "kamalesh@homelab",
    "role": "Data Engineer, Automation Specialist",
    "base": "Chennai, India",
    "edu": "B.Tech IT, Rajalakshmi Engineering College",
    "shell": "bash, python",
    "stack": "n8n, Playwright, BigQuery, Docker",
    "homelab": "TrueNAS, Docker, Rclone",
    "status": "open for work",
    "mission": "building workflows that scale.",
}

# Exact 5 skill categories from your README
SKILLS = [
    ("automation",      "n8n · Claude · Postman · Webhooks + CRON",            92, CYAN),
    ("web-scraping",    "Playwright · Selenium · Puppeteer · Scrapling · Lightpanda", 95, GREEN),
    ("devops-infra",    "Docker · Linux · GitHub Actions · Rclone · TrueNAS",  86, BLUE),
    ("data-processing", "BigQuery · PostgreSQL · Pandas · NumPy · ETL",        94, AMBER),
    ("languages",       "Python · Shell Script",                               90, VIOLET),
]


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def fetch_json(url: str):
    headers = {
        "User-Agent": f"{USERNAME}-btop-readme",
        "Accept": "application/vnd.github+json",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_public_profile_and_repos():
    """Fetches public user metadata and strictly public, non-fork repos."""
    try:
        user = fetch_json(f"https://api.github.com/users/{USERNAME}")
        repos_raw = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=pushed&per_page=100"
        )
        public_repos = [
            r for r in repos_raw
            if not r.get("private", False)
            and not r.get("fork", False)
            and r.get("name", "").lower() != USERNAME.lower()
        ]
        return user, public_repos, True
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return {"name": "Kamalesh", "followers": None}, [], False


def svg_wrap(width: int, height: int, body: str, aria: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(aria)}">\n'
        f'  <style>\n'
        f'    text {{ font-family: {FONT}; }}\n'
        f'    @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}\n'
        f'    .pulse {{ animation: pulse 2s ease-in-out infinite; }}\n'
        f'  </style>\n'
        f'  <rect x="0.6" y="0.6" width="{width - 1.2}" height="{height - 1.2}" rx="8" '
        f'fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>\n'
        f'  <g font-family="{FONT}">\n{body}\n  </g>\n'
        f'</svg>\n'
    )


def panel_title(x: int, y: int, label: str, color: str = CYAN) -> str:
    pad_w = len(label) * 7.4 + 20
    return (
        f'  <rect x="{x}" y="{y - 13}" width="{pad_w:.0f}" height="18" rx="4" fill="{BG}"/>\n'
        f'  <text x="{x + 10}" y="{y}" fill="{color}" font-size="12" font-weight="700">{esc(label)}</text>'
    )


def write_svg(filename: str, content: str):
    with open(os.path.join(OUT_DIR, filename), "w", encoding="utf-8") as f:
        f.write(content)


def build_header(user: dict, public_count: int, online: bool):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    repo_label = str(public_count) if online else "sync on action"
    followers = user.get("followers")
    followers_label = str(followers) if followers is not None else "live"

    body = f"""
  <rect x="12" y="14" width="872" height="176" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  {panel_title(26, 18, "btop++ // whoami & neofetch", CYAN)}

  <text x="28" y="44" fill="{GREEN}" font-size="13" font-weight="700">{esc(PROFILE["handle"])}</text>
  <text x="172" y="44" fill="{MUTED}" font-size="12">│  {esc(PROFILE["role"])}</text>
  <text x="645" y="44" fill="{MUTED}" font-size="11">SYNC: {esc(now)}</text>
  <line x1="26" y1="54" x2="870" y2="54" stroke="{BORDER}"/>

  <text x="28" y="76" fill="{CYAN}" font-size="12" font-weight="700">BASE</text>
  <text x="108" y="76" fill="{TEXT}" font-size="12">{esc(PROFILE["base"])}</text>
  <text x="530" y="76" fill="{BLUE}" font-size="12" font-weight="700">SHELL</text>
  <text x="615" y="76" fill="{TEXT}" font-size="12">{esc(PROFILE["shell"])}</text>

  <text x="28" y="98" fill="{CYAN}" font-size="12" font-weight="700">EDU</text>
  <text x="108" y="98" fill="{TEXT}" font-size="12">{esc(PROFILE["edu"])}</text>
  <text x="530" y="98" fill="{BLUE}" font-size="12" font-weight="700">HOMELAB</text>
  <text x="615" y="98" fill="{TEXT}" font-size="12">{esc(PROFILE["homelab"])}</text>

  <text x="28" y="120" fill="{CYAN}" font-size="12" font-weight="700">STACK</text>
  <text x="108" y="120" fill="{TEXT}" font-size="12">{esc(PROFILE["stack"])}</text>
  <text x="530" y="120" fill="{AMBER}" font-size="12" font-weight="700">PUBLIC</text>
  <text x="615" y="120" fill="{CYAN}" font-size="12">{esc(repo_label)} repos · {esc(followers_label)} followers</text>

  <line x1="26" y1="136" x2="870" y2="136" stroke="{BORDER}"/>
  <circle cx="34" cy="158" r="4.5" fill="{GREEN}" class="pulse"/>
  <text x="48" y="162" fill="{GREEN}" font-size="12" font-weight="700">{esc(PROFILE["status"])}</text>
  <text x="172" y="162" fill="{AMBER}" font-size="12">▸ mission: {esc(PROFILE["mission"])}</text>
  <text x="720" y="162" fill="{CYAN}" font-size="12">⣀⣤⣶⣿⣶⣤⣀⣤⣶⣿</text>
"""
    write_svg(
        "btop-header.svg",
        svg_wrap(896, 204, body, "btop telemetry: whoami and system info for Kamalesh"),
    )


def build_cta(filename: str, key: str, label: str, url_text: str, accent: str, aria: str):
    body = f"""
  <rect x="10" y="10" width="420" height="44" rx="6" fill="{PANEL}" stroke="{accent}" stroke-opacity="0.65"/>
  <text x="24" y="36" fill="{accent}" font-size="12" font-weight="700">[{esc(key)}] {esc(label)}</text>
  <text x="150" y="36" fill="{TEXT}" font-size="12">{esc(url_text)}</text>
  <text x="406" y="36" fill="{MUTED}" font-size="13">↗</text>
"""
    write_svg(filename, svg_wrap(440, 64, body, aria))


def build_skills():
    rows = []
    y = 48
    for cat, stack, pct, color in SKILLS:
        bar_w = int(156 * (pct / 100))
        rows.append(
            f'  <text x="28" y="{y}" fill="{color}" font-size="12" font-weight="700">{esc(cat)}</text>\n'
            f'  <rect x="162" y="{y - 10}" width="156" height="11" rx="3" fill="{BG}" stroke="{BORDER}"/>\n'
            f'  <rect x="162" y="{y - 10}" width="{bar_w}" height="11" rx="3" fill="{color}" fill-opacity="0.88"/>\n'
            f'  <text x="328" y="{y}" fill="{TEXT}" font-size="12">{pct}%</text>\n'
            f'  <text x="372" y="{y}" fill="{MUTED}" font-size="12">{esc(stack)}</text>'
        )
        y += 28

    height = y + 14
    body = (
        f'  <rect x="12" y="14" width="872" height="{height - 26}" rx="6" fill="{PANEL}" stroke="{BORDER}"/>\n'
        f'  {panel_title(26, 18, "cpu // skills telemetry", GREEN)}\n'
        + "\n".join(rows)
    )
    write_svg(
        "btop-skills.svg",
        svg_wrap(896, height, body, "Skills telemetry: automation, web-scraping, devops-infra, data-processing, languages"),
    )


def build_public_repos_table(public_repos: list, online: bool):
    top_repos = public_repos[:6]
    rows = [
        f'  <text x="28" y="46" fill="{MUTED}" font-size="11" font-weight="700">PID</text>',
        f'  <text x="84" y="46" fill="{MUTED}" font-size="11" font-weight="700">PUBLIC REPOSITORY</text>',
        f'  <text x="315" y="46" fill="{MUTED}" font-size="11" font-weight="700">LANG</text>',
        f'  <text x="425" y="46" fill="{MUTED}" font-size="11" font-weight="700">STARS</text>',
        f'  <text x="500" y="46" fill="{MUTED}" font-size="11" font-weight="700">PUSHED</text>',
        f'  <text x="610" y="46" fill="{MUTED}" font-size="11" font-weight="700">DESCRIPTION</text>',
        f'  <line x1="24" y1="54" x2="872" y2="54" stroke="{BORDER}"/>',
    ]

    y = 76
    if not online:
        rows.append(
            f'  <text x="28" y="{y}" fill="{AMBER}" font-size="12">'
            f'Run "python build_assets.py" or trigger the "Update btop Telemetry Assets" workflow to populate live public repos.</text>'
        )
        y += 26
    elif not top_repos:
        rows.append(
            f'  <text x="28" y="{y}" fill="{MUTED}" font-size="12">No public non-fork repositories found for {esc(USERNAME)}.</text>'
        )
        y += 26
    else:
        for idx, r in enumerate(top_repos, start=1):
            pid = 1000 + idx * 17
            name = (r.get("name") or "")[:24]
            lang = (r.get("language") or "—")[:12]
            stars = r.get("stargazers_count", 0)
            pushed = (r.get("pushed_at") or "")[:10]
            desc = ((r.get("description") or "Public repository").strip())[:34]
            rows.append(
                f'  <text x="28" y="{y}" fill="{DIM}" font-size="12">{pid}</text>\n'
                f'  <text x="84" y="{y}" fill="{CYAN}" font-size="12" font-weight="700">{esc(name)}</text>\n'
                f'  <text x="315" y="{y}" fill="{GREEN}" font-size="12">{esc(lang)}</text>\n'
                f'  <text x="425" y="{y}" fill="{AMBER}" font-size="12">★ {stars}</text>\n'
                f'  <text x="500" y="{y}" fill="{BLUE}" font-size="12">{esc(pushed)}</text>\n'
                f'  <text x="610" y="{y}" fill="{TEXT}" font-size="12">{esc(desc)}</text>'
            )
            y += 26

    height = y + 12
    body = (
        f'  <rect x="12" y="14" width="872" height="{height - 26}" rx="6" fill="{PANEL}" stroke="{BORDER}"/>\n'
        f'  {panel_title(26, 18, "proc // public github repositories", AMBER)}\n'
        + "\n".join(rows)
    )
    write_svg(
        "btop-repos.svg",
        svg_wrap(896, height, body, "Public GitHub repositories as btop process table"),
    )


def build_section_bar(filename: str, title: str, right_tag: str, color: str, aria: str):
    body = f"""
  <rect x="12" y="8" width="872" height="28" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  <text x="26" y="26" fill="{color}" font-size="12" font-weight="700">▸ {esc(title)}</text>
  <text x="720" y="26" fill="{MUTED}" font-size="11">{esc(right_tag)}</text>
"""
    write_svg(filename, svg_wrap(896, 44, body, aria))


def build_footer():
    body = f"""
  <rect x="12" y="8" width="872" height="32" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  <text x="26" y="28" fill="{CYAN}" font-size="12" font-weight="700">[q] exit</text>
  <text x="108" y="28" fill="{MUTED}" font-size="12">│  open portfolio → kamaleshayyappan1145.web.app</text>
  <text x="742" y="28" fill="{GREEN}" font-size="12">● btop telemetry</text>
"""
    write_svg("btop-footer.svg", svg_wrap(896, 48, body, "exit: open portfolio"))


def main():
    user, public_repos, online = get_public_profile_and_repos()
    build_header(user, len(public_repos), online)
    build_cta(
        "cta-portfolio.svg", "F1", "PORTFOLIO", "kamaleshayyappan1145.web.app", CYAN,
        "F1 Portfolio: kamaleshayyappan1145.web.app",
    )
    build_cta(
        "cta-linkedin.svg", "F2", "LINKEDIN", "linkedin.com/in/kamalesh-a-p", BLUE,
        "F2 LinkedIn: linkedin.com/in/kamalesh-a-p",
    )
    build_skills()
    build_public_repos_table(public_repos, online)
    build_section_bar("btop-streak-bar.svg", "net // gh streak", "live streak stats", AMBER, "Panel: gh streak telemetry")
    build_section_bar("btop-snake-bar.svg", "mem // contribution snake", "github actions svg", GREEN, "Panel: contribution graph snake")
    build_footer()
    mode = f"{len(public_repos)} public repos" if online else "offline template (syncs live via Actions)"
    print(f"Generated btop SVGs in ./{OUT_DIR} ({mode}).")


if __name__ == "__main__":
    main()
