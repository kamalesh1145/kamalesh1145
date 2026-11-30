import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = "kamalesh1145"
OUT_DIR = "assets"
os.makedirs(OUT_DIR, exist_ok=True)

# btop palette (matches GitHub Dark #0D1117)
BG = "#0D1117"
PANEL = "#11161F"
BORDER = "#21262D"
CYAN = "#00E5FF"
GREEN = "#3FB950"
AMBER = "#F59E0B"
BLUE = "#60A5FA"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def fetch_json(url: str):
    headers = {"User-Agent": f"{USERNAME}-btop-readme", "Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_public_profile_and_repos():
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos_raw = fetch_json(
        f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=pushed&per_page=100"
    )
    # Strictly public, non-fork, non-profile repos
    public_repos = [
        r for r in repos_raw
        if not r.get("private", False)
        and not r.get("fork", False)
        and r.get("name", "").lower() != USERNAME.lower()
    ]
    return user, public_repos


def svg_wrap(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">\n'
        f'  <style>text {{ font-family: {FONT}; }}</style>\n'
        f'  <rect width="{width}" height="{height}" rx="8" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def panel_title(x: int, y: int, label: str, color: str = CYAN) -> str:
    pad_w = len(label) * 7.6 + 18
    return (
        f'  <rect x="{x}" y="{y - 13}" width="{pad_w:.0f}" height="18" rx="4" fill="{BG}"/>\n'
        f'  <text x="{x + 9}" y="{y}" fill="{color}" font-size="12" font-weight="700">{html.escape(label)}</text>'
    )


def write_svg(filename: str, content: str):
    with open(os.path.join(OUT_DIR, filename), "w", encoding="utf-8") as f:
        f.write(content)


def build_header(user: dict, public_count: int):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    name = html.escape(user.get("name") or "Kamalesh")
    followers = user.get("followers", 0)
    body = f"""
  <rect x="12" y="14" width="872" height="108" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  {panel_title(26, 18, "btop++ // whoami & neofetch", CYAN)}
  <text x="28" y="46" fill="{GREEN}" font-size="13" font-weight="700">USER</text>
  <text x="115" y="46" fill="{TEXT}" font-size="13">{name} ({USERNAME})</text>
  <text x="640" y="46" fill="{MUTED}" font-size="12">SYNC: {now}</text>

  <text x="28" y="70" fill="{BLUE}" font-size="13" font-weight="700">HOST</text>
  <text x="115" y="70" fill="{TEXT}" font-size="13">github.com/{USERNAME}</text>
  <text x="640" y="70" fill="{CYAN}" font-size="12">PUBLIC REPOS: {public_count}</text>

  <text x="28" y="94" fill="{AMBER}" font-size="13" font-weight="700">STATUS</text>
  <text x="115" y="94" fill="{GREEN}" font-size="13">● ONLINE</text>
  <text x="200" y="94" fill="{MUTED}" font-size="13">|  automation · web-scraping · devops-infra · data-processing</text>
  <text x="640" y="94" fill="{AMBER}" font-size="12">FOLLOWERS: {followers}</text>
"""
    write_svg("btop-header.svg", svg_wrap(896, 134, body))


def build_cta(filename: str, key: str, label: str, url_text: str, accent: str):
    body = f"""
  <rect x="10" y="12" width="420" height="44" rx="6" fill="{PANEL}" stroke="{accent}" stroke-opacity="0.65"/>
  <text x="24" y="39" fill="{accent}" font-size="13" font-weight="700">[{key}] {html.escape(label)}</text>
  <text x="155" y="39" fill="{TEXT}" font-size="12">{html.escape(url_text)}</text>
  <text x="406" y="39" fill="{MUTED}" font-size="13">↗</text>
"""
    write_svg(filename, svg_wrap(440, 68, body))


def build_skills():
    # Exact 5 categories from your current README
    skills = [
        ("automation",      "Playwright · Selenium · Cron · CI/CD",      90, CYAN),
        ("web-scraping",    "Requests · BeautifulSoup · API Intercept",  92, GREEN),
        ("devops-infra",    "Docker · Linux · SSH · GitHub Actions",     82, BLUE),
        ("data-processing", "ETL · Spark · SQL · Parquet · Pipelines",   94, AMBER),
        ("languages",       "Python · Node.js · Java · Scala · SQL",     90, CYAN),
    ]
    rows = []
    y = 48
    for cat, stack, pct, color in skills:
        bar_w = int(180 * (pct / 100))
        rows.append(
            f'  <text x="28" y="{y}" fill="{color}" font-size="13" font-weight="700">{cat:<16}</text>\n'
            f'  <rect x="175" y="{y - 11}" width="180" height="12" rx="3" fill="{BG}" stroke="{BORDER}"/>\n'
            f'  <rect x="175" y="{y - 11}" width="{bar_w}" height="12" rx="3" fill="{color}" fill-opacity="0.85"/>\n'
            f'  <text x="366" y="{y}" fill="{TEXT}" font-size="12">{pct}%</text>\n'
            f'  <text x="412" y="{y}" fill="{MUTED}" font-size="12">{html.escape(stack)}</text>'
        )
        y += 28

    height = y + 14
    body = (
        f'  <rect x="12" y="14" width="872" height="{height - 26}" rx="6" fill="{PANEL}" stroke="{BORDER}"/>\n'
        f'  {panel_title(26, 18, "cpu / skills telemetry", GREEN)}\n'
        + "\n".join(rows)
    )
    write_svg("btop-skills.svg", svg_wrap(896, height, body))


def build_public_repos_table(public_repos: list):
    top_repos = public_repos[:6]
    rows = [
        f'  <text x="28" y="46" fill="{MUTED}" font-size="12" font-weight="700">PID</text>',
        f'  <text x="86" y="46" fill="{MUTED}" font-size="12" font-weight="700">REPO (PUBLIC)</text>',
        f'  <text x="320" y="46" fill="{MUTED}" font-size="12" font-weight="700">LANG</text>',
        f'  <text x="440" y="46" fill="{MUTED}" font-size="12" font-weight="700">STARS</text>',
        f'  <text x="515" y="46" fill="{MUTED}" font-size="12" font-weight="700">UPDATED</text>',
        f'  <text x="625" y="46" fill="{MUTED}" font-size="12" font-weight="700">DESCRIPTION</text>',
        f'  <line x1="24" y1="54" x2="872" y2="54" stroke="{BORDER}"/>',
    ]

    y = 76
    if not top_repos:
        rows.append(
            f'  <text x="28" y="{y}" fill="{MUTED}" font-size="13">No public repositories found.</text>'
        )
        y += 26
    else:
        for idx, r in enumerate(top_repos, start=1):
            pid = 1000 + idx * 17
            name = html.escape((r.get("name") or "")[:24])
            lang = html.escape((r.get("language") or "—")[:12])
            stars = r.get("stargazers_count", 0)
            pushed = (r.get("pushed_at") or "")[:10]
            desc = html.escape(((r.get("description") or "Public repository").strip())[:32])
            rows.append(
                f'  <text x="28" y="{y}" fill="{MUTED}" font-size="12">{pid}</text>\n'
                f'  <text x="86" y="{y}" fill="{CYAN}" font-size="12" font-weight="700">{name}</text>\n'
                f'  <text x="320" y="{y}" fill="{GREEN}" font-size="12">{lang}</text>\n'
                f'  <text x="440" y="{y}" fill="{AMBER}" font-size="12">★ {stars}</text>\n'
                f'  <text x="515" y="{y}" fill="{BLUE}" font-size="12">{pushed}</text>\n'
                f'  <text x="625" y="{y}" fill="{TEXT}" font-size="12">{desc}</text>'
            )
            y += 26

    height = y + 12
    body = (
        f'  <rect x="12" y="14" width="872" height="{height - 26}" rx="6" fill="{PANEL}" stroke="{BORDER}"/>\n'
        f'  {panel_title(26, 18, "proc // public github repositories", AMBER)}\n'
        + "\n".join(rows)
    )
    write_svg("btop-repos.svg", svg_wrap(896, height, body))


def build_section_bar(filename: str, title: str, right_tag: str, color: str):
    body = f"""
  <rect x="12" y="8" width="872" height="28" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  <text x="26" y="26" fill="{color}" font-size="12" font-weight="700">▸ {html.escape(title)}</text>
  <text x="740" y="26" fill="{MUTED}" font-size="11">{html.escape(right_tag)}</text>
"""
    write_svg(filename, svg_wrap(896, 44, body))


def build_footer():
    body = f"""
  <rect x="12" y="8" width="872" height="32" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  <text x="26" y="28" fill="{CYAN}" font-size="12" font-weight="700">[q] exit</text>
  <text x="108" y="28" fill="{MUTED}" font-size="12">│  open portfolio → kamaleshayyappan1145.web.app</text>
  <text x="742" y="28" fill="{GREEN}" font-size="12">● btop telemetry</text>
"""
    write_svg("btop-footer.svg", svg_wrap(896, 48, body))


def main():
    user, public_repos = get_public_profile_and_repos()
    build_header(user, len(public_repos))
    build_cta("cta-portfolio.svg", "F1", "PORTFOLIO", "kamaleshayyappan1145.web.app", CYAN)
    build_cta("cta-linkedin.svg", "F2", "LINKEDIN", "linkedin.com/in/kamalesh-a-p", BLUE)
    build_skills()
    build_public_repos_table(public_repos)
    build_section_bar("btop-streak-bar.svg", "net / gh streak", "live demodab feed", AMBER)
    build_section_bar("btop-snake-bar.svg", "mem / contribution snake", "github actions svg", GREEN)
    build_footer()
    print(f"Generated btop SVGs in ./{OUT_DIR} ({len(public_repos)} public repos).")


if __name__ == "__main__":
    main()
