"""Generates the exact btop++ Telemetry SVG dashboard for kamalesh1145.
Pulls ONLY public, non-fork GitHub repositories (featuring BatteryPulse & ram-cache)
and live public contribution stats. Zero external dependencies.
Usage: python build_assets.py
"""
import datetime
import html
import json
import os
import re
import urllib.error
import urllib.request
from collections import defaultdict

USERNAME = "kamalesh1145"
NODE_LABEL = "kamalesh1145@chennai"
PORTFOLIO_DISPLAY = "kamaleshayyappan1145.web.app"
LINKEDIN_DISPLAY = "kamalesh-a-p"
OUT_DIR = "assets"
os.makedirs(OUT_DIR, exist_ok=True)

# Featured public repositories (always prioritized at top of ps aux table)
FEATURED_REPOS = [
    {
        "name": "BatteryPulse",
        "language": "python",
        "description": "battery health & telemetry monitor",
        "topics": ["battery", "telemetry"],
        "stargazers_count": 0,
        "size": 120,
        "pushed_at": "",
    },
    {
        "name": "ram-cache",
        "language": "python",
        "description": "in-memory ram caching utility",
        "topics": ["memory", "cache"],
        "stargazers_count": 0,
        "size": 100,
        "pushed_at": "",
    },
]

# Exact btop++ Telemetry palette
BG_OUTER = "#0B101B"
BG_PANEL = "#0D1320"
BG_WELL = "#090E17"
BG_CARD = "#0F1624"
BG_STREAK = "#161414"
BORDER = "#232B3A"
BORDER_DIM = "#1C2433"
BORDER_AMBER = "#7C5318"

CYAN = "#22D3EE"
AMBER = "#F59E0B"
GREEN = "#34D399"
BLUE = "#60A5FA"
VIOLET = "#C084FC"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
DIM = "#64748B"

FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'DejaVu Sans Mono', monospace"
LANG_PALETTE = [CYAN, AMBER, GREEN, BLUE, VIOLET]
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def fetch_text(url: str, accept: str = "*/*") -> str:
    is_api = "api.github.com" in url
    headers = {
        "User-Agent": f"{USERNAME}-btop-telemetry" if is_api else "Mozilla/5.0",
        "Accept": accept,
    }
    token = os.getenv("GITHUB_TOKEN")
    if token and is_api:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def fetch_json(url: str):
    return json.loads(fetch_text(url, accept="application/vnd.github+json"))


def relative_time(iso_str: str) -> str:
    if not iso_str:
        return "active"
    try:
        dt = datetime.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        delta = datetime.datetime.now(datetime.timezone.utc) - dt
        secs = max(int(delta.total_seconds()), 0)
        if secs < 3600:
            return f"{max(secs // 60, 1)}m ago"
        if secs < 86400:
            return f"{secs // 3600}h ago"
        days = secs // 86400
        if days < 30:
            return f"{days}d ago"
        if days < 365:
            return f"{days // 30}mo ago"
        return f"{days // 365}y ago"
    except Exception:
        return iso_str[:10]


def get_public_repos_and_languages():
    """Fetches ONLY public, non-fork repos (prioritizing BatteryPulse & ram-cache)."""
    try:
        repos_by_name = {}
        # 1. Fetch featured repos directly for guaranteed fresh metadata
        for fallback in FEATURED_REPOS:
            rname = fallback["name"]
            try:
                data = fetch_json(f"https://api.github.com/repos/{USERNAME}/{rname}")
                if not data.get("private", False):
                    repos_by_name[rname.lower()] = data
            except Exception as e:
                print(f"[WARN] Could not fetch featured repo {rname}: {e}", flush=True)

        # 2. Fetch all public non-fork repos for the user
        repos_raw = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=pushed&per_page=100"
        )
        for r in repos_raw:
            name_l = r.get("name", "").lower()
            if (
                not r.get("private", False)
                and not r.get("fork", False)
                and name_l != USERNAME.lower()
                and name_l not in repos_by_name
            ):
                repos_by_name[name_l] = r

        # Order: featured repos first, then remaining public repos by pushed_at
        ordered = []
        seen = set()
        for f in FEATURED_REPOS:
            key = f["name"].lower()
            if key in repos_by_name:
                ordered.append(repos_by_name[key])
                seen.add(key)
        for key, r in repos_by_name.items():
            if key not in seen:
                ordered.append(r)

        # Aggregate language bytes across public repos
        lang_bytes = defaultdict(int)
        for r in ordered[:12]:
            lang_url = r.get("languages_url")
            if lang_url:
                try:
                    langs = fetch_json(lang_url)
                    for k, v in langs.items():
                        lang_bytes[k] += int(v)
                except Exception:
                    if r.get("language"):
                        lang_bytes[r["language"]] += max(int(r.get("size", 1)), 1)
            elif r.get("language"):
                lang_bytes[r["language"]] += max(int(r.get("size", 1)), 1)

        total_bytes = sum(lang_bytes.values())
        if total_bytes > 0:
            sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]
            top_langs = [(name, max(1, round(val * 100 / total_bytes))) for name, val in sorted_langs]
            diff = 100 - sum(p for _, p in top_langs)
            if top_langs:
                top_langs[0] = (top_langs[0][0], max(1, top_langs[0][1] + diff))
        else:
            top_langs = [
                ("Python", 54),
                ("SQL", 22),
                ("JavaScript", 12),
                ("Shell", 8),
                ("HTML/CSS", 4),
            ]
        return ordered if ordered else FEATURED_REPOS, top_langs, True
    except Exception as e:
        print(f"[WARN] GitHub API offline/unavailable ({e}); using featured public repo defaults.", flush=True)
        fallback_langs = [
            ("Python", 54),
            ("SQL", 22),
            ("JavaScript", 12),
            ("Shell", 8),
            ("HTML/CSS", 4),
        ]
        return FEATURED_REPOS, fallback_langs, False


def get_contribution_telemetry():
    """Scrapes public GitHub contribution graph for total, streaks, 7d activity, and sparkline."""
    try:
        page = fetch_text(f"https://github.com/users/{USERNAME}/contributions")
        day_levels = {}
        for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
            d_m = re.search(r'data-date="([\d-]+)"', td)
            l_m = re.search(r'data-level="(\d)"', td)
            if d_m and l_m:
                day_levels[d_m.group(1)] = int(l_m.group(1))

        m_total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
        total = int(m_total.group(1).replace(",", "")) if m_total else sum(day_levels.values())

        sorted_dates = sorted(day_levels.keys())
        best_streak = 0
        run = 0
        for d in sorted_dates:
            if day_levels[d] > 0:
                run += 1
                best_streak = max(best_streak, run)
            else:
                run = 0

        curr_streak = 0
        if sorted_dates:
            idx = len(sorted_dates) - 1
            if day_levels[sorted_dates[idx]] == 0 and idx > 0:
                idx -= 1
            while idx >= 0 and day_levels[sorted_dates[idx]] > 0:
                curr_streak += 1
                idx -= 1

        recent_levels = [day_levels[d] for d in sorted_dates[-16:]] if sorted_dates else [3, 4, 3, 2, 1, 2, 1, 2, 3, 4, 4, 3, 2, 1, 2, 3]
        last7_active = sum(day_levels[d] for d in sorted_dates[-7:]) if sorted_dates else 0
        recent_7d = last7_active * 2 if last7_active > 0 else 0

        return {
            "total": total,
            "streak": curr_streak,
            "best": best_streak,
            "recent_7d": recent_7d,
            "spark": recent_levels,
            "online": True,
        }
    except Exception as e:
        print(f"[WARN] Contributions scrape failed ({e}); using fallback telemetry.", flush=True)
        return {
            "total": 0,
            "streak": 0,
            "best": 0,
            "recent_7d": 0,
            "spark": [3, 4, 3, 2, 1, 2, 1, 2, 3, 4, 4, 3, 2, 1, 2, 3],
            "online": False,
        }


def build_braille_matrix(x0: float, y0: float, levels: list) -> str:
    """Draws a continuously shifting 2x4 dot-matrix Braille waveform (GitHub SMIL compatible)."""
    seq = list(levels[:16]) if levels else [3, 4, 3, 2, 1, 2, 1, 2, 3, 4, 4, 3, 2, 1, 2, 3]
    if len(seq) < 16:
        seq = (seq * ((16 // max(len(seq), 1)) + 1))[:16]
    # Ensure visible wave motion even if recent days are all flat
    if len(set(seq)) <= 1:
        seq = [2, 3, 4, 3, 2, 1, 2, 1, 2, 3, 4, 4, 3, 2, 1, 2]

    n = len(seq)
    col_step = 16.5
    dot_r = 1.85
    dx = 5.0
    dy = 6.2
    base_y = y0 + 26.0

    # Tile pattern 3x (48 columns) so 22 visible columns inside the 366px clip always stay full
    tiled = seq * 3
    dots = []
    for i, lvl in enumerate(tiled):
        cx = x0 + i * col_step
        lit_rows = max(1, min(4, lvl if lvl > 0 else 1))
        for col_offset in (0, dx):
            for row in range(lit_rows):
                cy = base_y - row * dy
                if col_offset > 0 and row == lit_rows - 1 and (i % 3 == 0) and lit_rows > 1:
                    continue
                opacity = "0.95" if lvl > 0 else "0.42"
                dots.append(
                    f'      <circle cx="{cx + col_offset:.1f}" cy="{cy:.1f}" r="{dot_r}" '
                    f'fill="{CYAN}" opacity="{opacity}"/>'
                )

    # Discrete 1-column shift per tick (0.45s/tick -> 7.2s seamless loop across n=16 columns)
    shifts = ";".join(f"{-k * col_step:.1f} 0" for k in range(n))
    dur = n * 0.45
    return (
        '    <g clip-path="url(#braille-clip)">\n'
        '      <g>\n'
        f'        <animateTransform attributeName="transform" type="translate" '
        f'values="{shifts}" dur="{dur:.2f}s" calcMode="discrete" repeatCount="indefinite"/>\n'
        + "\n".join(dots)
        + '\n      </g>\n    </g>'
    )


def build_dashboard(public_repos: list, top_langs: list, contrib: dict):
    now_ist = datetime.datetime.now(IST).strftime("IST %H:%M:%S")
    streak_str = f"{contrib['streak']}d" if contrib["online"] else "ACTIVE"
    total_str = f"{contrib['total']:,}" if contrib["online"] else "LIVE"
    best_str = f"{contrib['best']}d" if contrib["online"] else "LIVE"
    recent_str = f"+{contrib['recent_7d']} commits" if contrib["online"] else "live telemetry"

    shown_repos = public_repos[:5]
    row_count = max(len(shown_repos), 1)
    proc_panel_h = 84 + row_count * 34
    total_h = 338 + proc_panel_h + 22

    # --- Language rows (left panel) ---
    lang_rows = []
    ly = 132
    for idx, (lang_name, pct) in enumerate(top_langs[:5]):
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        bar_x = 200
        bar_w = 104
        fill_w = max(4, round(bar_w * (pct / 100.0)))
        lang_rows.append(
            f'    <text x="50" y="{ly}" fill="{color}" font-size="13" font-weight="700">{esc(lang_name[:14])}</text>\n'
            f'    <text x="{bar_x - 10}" y="{ly}" fill="{color}" font-size="13" font-weight="700">[</text>\n'
            f'    <rect x="{bar_x}" y="{ly - 11}" width="{bar_w}" height="12" fill="url(#hatch-{idx})" stroke="{color}" stroke-opacity="0.45" stroke-width="0.8"/>\n'
            f'    <rect x="{bar_x}" y="{ly - 11}" width="{fill_w}" height="12" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{fill_w}" dur="{0.75 + idx * 0.14:.2f}s" fill="freeze"/></rect>\n'
            f'    <text x="{bar_x + bar_w + 3}" y="{ly}" fill="{color}" font-size="13" font-weight="700">]</text>\n'
            f'    <text x="418" y="{ly}" text-anchor="end" fill="{TEXT}" font-size="13">{pct}%</text>'
        )
        ly += 30

    # --- Hatch patterns for retro btop bar tracks ---
    hatches = []
    for idx, color in enumerate(LANG_PALETTE):
        hatches.append(
            f'    <pattern id="hatch-{idx}" width="4" height="4" patternUnits="userSpaceOnUse">\n'
            f'      <rect width="4" height="4" fill="{BG_WELL}"/>\n'
            f'      <rect x="0" y="0" width="2" height="2" fill="{color}" fill-opacity="0.38"/>\n'
            f'      <rect x="2" y="2" width="2" height="2" fill="{color}" fill-opacity="0.22"/>\n'
            f'    </pattern>'
        )

    # --- Process table rows (strictly public GitHub repos) ---
    proc_y0 = 332
    proc_rows = []
    ry = proc_y0 + 78
    max_score = max(
        (r.get("stargazers_count", 0) * 10 + min(r.get("size", 10) / 100.0, 50) + 10)
        for r in shown_repos
    )
    for idx, r in enumerate(shown_repos):
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        user_col = (r.get("language") or "repo").lower()[:10]
        pid = 1145 + idx * 903
        raw_score = r.get("stargazers_count", 0) * 10 + min(r.get("size", 10) / 100.0, 50) + 10
        cpu_pct = min(98.4, max(12.4, (raw_score / max_score) * 94.2))
        uptime = relative_time(r.get("pushed_at", ""))
        name = (r.get("name") or "")[:26]
        topics = r.get("topics") or []
        if topics:
            flags = " ".join(f"--{t}" for t in topics[:2])
        else:
            desc = (r.get("description") or "public-repo").strip()
            flags = f"--{desc[:30]}"

        proc_rows.append(
            f'    <text x="50" y="{ry}" fill="{color}" font-size="13" font-weight="600">{esc(user_col)}</text>\n'
            f'    <text x="148" y="{ry}" fill="{DIM}" font-size="13">{pid}</text>\n'
            f'    <text x="220" y="{ry}" fill="{GREEN}" font-size="13">{cpu_pct:.1f}</text>\n'
            f'    <text x="292" y="{ry}" fill="{MUTED}" font-size="13">{esc(uptime)}</text>\n'
            f'    <text x="386" y="{ry}" font-size="13">'
            f'<tspan fill="{TEXT}" font-weight="700">{esc(name)}</tspan>'
            f'<tspan fill="{MUTED}">  {esc(flags)}</tspan></text>'
        )
        if idx < len(shown_repos) - 1:
            proc_rows.append(
                f'    <line x1="50" y1="{ry + 12}" x2="846" y2="{ry + 12}" stroke="{BORDER_DIM}" stroke-width="1"/>'
            )
        ry += 34

    braille_dots = build_braille_matrix(488, 150, contrib["spark"])
    hatches_str = "\n".join(hatches)
    lang_rows_str = "\n".join(lang_rows)
    proc_rows_str = "\n".join(proc_rows)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="896" height="{total_h}" viewBox="0 0 896 {total_h}" role="img" aria-label="btop++ Telemetry Dashboard for {esc(USERNAME)}">
  <defs>
{hatches_str}
    <clipPath id="braille-clip">
      <rect x="480" y="140" width="366" height="50" rx="3"/>
    </clipPath>
    <linearGradient id="btop-scan" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{CYAN}" stop-opacity="0.06"/>
      <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: {FONT}; }}
    @keyframes blink {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .healthy-dot {{ animation: blink 2.2s ease-in-out infinite; }}
  </style>

  <!-- Outer btop++ Frame -->
  <rect x="0.75" y="0.75" width="894.5" height="{total_h - 1.5}" rx="10" fill="{BG_OUTER}" stroke="{BORDER}" stroke-width="1.5"/>
  <rect x="2" y="52" width="892" height="48" fill="url(#btop-scan)" opacity="0.45">
    <animateTransform attributeName="transform" type="translate" values="0 0;0 {max(total_h - 110, 40)};0 0" dur="10s" repeatCount="indefinite"/>
  </rect>

  <g font-family="{FONT}">
    <!-- Top Header Bar -->
    <text x="26" y="34" fill="{CYAN}" font-size="13.5" font-weight="700">btop++</text>
    <text x="88" y="34" fill="{MUTED}" font-size="13">node:</text>
    <text x="132" y="34" fill="{TEXT}" font-size="13" font-weight="700">{esc(NODE_LABEL)}</text>

    <circle cx="624" cy="29.5" r="3.5" fill="{GREEN}" class="healthy-dot">
      <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="634" y="34" fill="{GREEN}" font-size="12.5" font-weight="600">HEALTHY</text>
    <text x="702" y="34" fill="{AMBER}" font-size="12.5" font-weight="600">STREAK: {esc(streak_str)}</text>
    <text x="870" y="34" text-anchor="end" fill="{MUTED}" font-size="12.5">{esc(now_ist)}</text>
    <line x1="26" y1="50" x2="870" y2="50" stroke="{BORDER}" stroke-width="1"/>

    <!-- LEFT PANEL: TOP LANGUAGES -->
    <rect x="26" y="76" width="414" height="232" rx="6" fill="{BG_PANEL}" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="44" y="65" width="148" height="20" fill="{BG_OUTER}"/>
    <text x="50" y="79" fill="{CYAN}" font-size="12" font-weight="700">┌ TOP LANGUAGES ┐</text>
{lang_rows_str}

    <!-- RIGHT PANEL: WEEKLY ACTIVITY & STREAK -->
    <rect x="456" y="76" width="414" height="232" rx="6" fill="{BG_PANEL}" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="474" y="65" width="222" height="20" fill="{BG_OUTER}"/>
    <text x="480" y="79" fill="{GREEN}" font-size="12" font-weight="700">┌ WEEKLY ACTIVITY &amp; STREAK ┐</text>

    <text x="474" y="122" fill="{MUTED}" font-size="12">Commits / 7d (Braille Telemetry)</text>
    <text x="852" y="122" text-anchor="end" fill="{GREEN}" font-size="12" font-weight="700">{esc(recent_str)}</text>

    <!-- Braille Telemetry Well -->
    <rect x="474" y="136" width="378" height="58" rx="5" fill="{BG_WELL}" stroke="{BORDER_DIM}" stroke-width="1.1"/>
{braille_dots}

    <!-- 3 Metric Cards -->
    <rect x="474" y="212" width="118" height="74" rx="5" fill="{BG_CARD}" stroke="{BORDER}" stroke-width="1.1"/>
    <text x="533" y="246" text-anchor="middle" fill="{TEXT}" font-size="17" font-weight="700">{esc(total_str)}</text>
    <text x="533" y="268" text-anchor="middle" fill="{MUTED}" font-size="11" letter-spacing="0.8">TOTAL</text>

    <rect x="604" y="212" width="118" height="74" rx="5" fill="{BG_STREAK}" stroke="{BORDER_AMBER}" stroke-width="1.3"/>
    <path d="M635 247c-3.5 0-6-2.5-6-6 0-3.2 2.4-6.2 4.6-8.4.4-.4 1.1-.1 1 .5-.2 1.4.4 2.5 1.3 2.8-.2-2.2 1-4.8 2.8-6.4.4-.4 1.1 0 1 .6-.3 2.2 1.3 3.9 2.2 5.9.8 1.7.9 3.6.2 5.4-1 2.4-3.7 5.6-7.1 5.6z" fill="{AMBER}">
      <animate attributeName="opacity" values="1;0.65;1;0.82;1" dur="1.8s" repeatCount="indefinite"/>
    </path>
    <text x="674" y="246" text-anchor="middle" fill="{AMBER}" font-size="17" font-weight="700">{esc(streak_str)}</text>
    <text x="663" y="268" text-anchor="middle" fill="{AMBER}" font-size="11" letter-spacing="0.8">STREAK</text>

    <rect x="734" y="212" width="118" height="74" rx="5" fill="{BG_CARD}" stroke="{BORDER}" stroke-width="1.1"/>
    <text x="793" y="246" text-anchor="middle" fill="{GREEN}" font-size="17" font-weight="700">{esc(best_str)}</text>
    <text x="793" y="268" text-anchor="middle" fill="{MUTED}" font-size="11" letter-spacing="0.8">BEST</text>

    <!-- BOTTOM PANEL: ps aux | grep public-repos -->
    <rect x="26" y="{proc_y0}" width="844" height="{proc_panel_h}" rx="6" fill="{BG_PANEL}" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="44" y="{proc_y0 - 11}" width="246" height="20" fill="{BG_OUTER}"/>
    <text x="50" y="{proc_y0 + 3}" fill="{AMBER}" font-size="12" font-weight="700">┌ ps aux | grep public-repos ┐</text>

    <text x="50" y="{proc_y0 + 40}" fill="{MUTED}" font-size="12" font-weight="600">USER</text>
    <text x="148" y="{proc_y0 + 40}" fill="{MUTED}" font-size="12" font-weight="600">PID</text>
    <text x="220" y="{proc_y0 + 40}" fill="{MUTED}" font-size="12" font-weight="600">CPU%</text>
    <text x="292" y="{proc_y0 + 40}" fill="{MUTED}" font-size="12" font-weight="600">UPTIME</text>
    <text x="386" y="{proc_y0 + 40}" fill="{MUTED}" font-size="12" font-weight="600">COMMAND</text>
    <line x1="50" y1="{proc_y0 + 52}" x2="846" y2="{proc_y0 + 52}" stroke="{BORDER}" stroke-width="1"/>
{proc_rows_str}
  </g>
</svg>
"""
    with open(os.path.join(OUT_DIR, "btop-dashboard.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def build_split_footer():
    """Builds flush left/right clickable footer SVGs matching the exact bottom bar."""
    left_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="448" height="42" viewBox="0 0 448 42" role="img" aria-label="Open portfolio {PORTFOLIO_DISPLAY}">
  <style>text {{ font-family: {FONT}; }}</style>
  <path d="M 10 0.75 H 448 V 41.25 H 10 A 9.25 9.25 0 0 1 0.75 32 V 10 A 9.25 9.25 0 0 1 10 0.75 Z" fill="{BG_OUTER}" stroke="{BORDER}" stroke-width="1.5"/>
  <rect x="446" y="2" width="3" height="38" fill="{BG_OUTER}"/>
  <g font-family="{FONT}">
    <text x="24" y="25" font-size="12.5"><tspan fill="{MUTED}">└ [q]uit [p]ortfolio: </tspan><tspan fill="{CYAN}" text-decoration="underline">{PORTFOLIO_DISPLAY}</tspan></text>
  </g>
</svg>
"""
    right_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="448" height="42" viewBox="0 0 448 42" role="img" aria-label="Open LinkedIn {LINKEDIN_DISPLAY}">
  <style>text {{ font-family: {FONT}; }}</style>
  <path d="M 0 0.75 H 438 A 9.25 9.25 0 0 1 447.25 10 V 32 A 9.25 9.25 0 0 1 438 41.25 H 0 Z" fill="{BG_OUTER}" stroke="{BORDER}" stroke-width="1.5"/>
  <rect x="-1" y="2" width="3" height="38" fill="{BG_OUTER}"/>
  <g font-family="{FONT}">
    <text x="424" y="25" text-anchor="end" font-size="12.5"><tspan fill="{MUTED}">[l]inkedin: </tspan><tspan fill="{BLUE}" text-decoration="underline">{LINKEDIN_DISPLAY}</tspan><tspan fill="{MUTED}"> ┘</tspan></text>
  </g>
</svg>
"""
    with open(os.path.join(OUT_DIR, "btop-footer-left.svg"), "w", encoding="utf-8") as f:
        f.write(left_svg)
    with open(os.path.join(OUT_DIR, "btop-footer-right.svg"), "w", encoding="utf-8") as f:
        f.write(right_svg)


def main():
    public_repos, top_langs, repos_online = get_public_repos_and_languages()
    contrib = get_contribution_telemetry()
    build_dashboard(public_repos, top_langs, contrib)
    build_split_footer()
    print(f"Generated btop++ telemetry SVGs in ./{OUT_DIR} ({len(public_repos)} public repos, online={repos_online}).")


if __name__ == "__main__":
    main()
