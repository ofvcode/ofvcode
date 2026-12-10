#!/usr/bin/env python3
"""Generate the OFVCODE(1) animated GitHub profile README SVGs (dark + light).

Runs both locally and inside GitHub Actions (.github/workflows/update.yml)
to keep the time-of-day band, commit telemetry, weekday cadence, language bar,
and recent commits live automatically.
"""
import base64
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES_DIR = os.path.join(ROOT, "sprites")
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

TZ = ZoneInfo("America/New_York")
USER = "ofvcode"

CLAUDE_ICON = "M4.709 15.955l4.72-2.647.08-.23-.08-.128H9.2l-.79-.048-2.698-.073-2.339-.097-2.266-.122-.571-.121L0 11.784l.055-.352.48-.321.686.06 1.52.103 2.278.158 1.652.097 2.449.255h.389l.055-.157-.134-.098-.103-.097-2.358-1.596-2.552-1.688-1.336-.972-.724-.491-.364-.462-.158-1.008.656-.722.881.06.225.061.893.686 1.908 1.476 2.491 1.833.365.304.145-.103.019-.073-.164-.274-1.355-2.446-1.446-2.49-.644-1.032-.17-.619a2.97 2.97 0 01-.104-.729L6.283.134 6.696 0l.996.134.42.364.62 1.414 1.002 2.229 1.555 3.03.456.898.243.832.091.255h.158V9.01l.128-1.706.237-2.095.23-2.695.08-.76.376-.91.747-.492.584.28.48.685-.067.444-.286 1.851-.559 2.903-.364 1.942h.212l.243-.242.985-1.306 1.652-2.064.73-.82.85-.904.547-.431h1.033l.76 1.129-.34 1.166-1.064 1.347-.881 1.142-1.264 1.7-.79 1.36.073.11.188-.02 2.856-.606 1.543-.28 1.841-.315.833.388.091.395-.328.807-1.969.486-2.309.462-3.439.813-.042.03.049.061 1.549.146.662.036h1.622l3.02.225.79.522.474.638-.079.485-1.215.62-1.64-.389-3.829-.91-1.312-.329h-.182v.11l1.093 1.068 2.006 1.81 2.509 2.33.127.578-.322.455-.34-.049-2.205-1.657-.851-.747-1.926-1.62h-.128v.17l.444.649 2.345 3.521.122 1.08-.17.353-.608.213-.668-.122-1.374-1.925-1.415-2.167-1.143-1.943-.14.08-.674 7.254-.316.37-.729.28-.607-.461-.322-.747.322-1.476.389-1.924.315-1.53.286-1.9.17-.632-.012-.042-.14.018-1.434 1.967-2.18 2.945-1.726 1.845-.414.164-.717-.37.067-.662.401-.589 2.388-3.036 1.44-1.882.93-1.086-.006-.158h-.055L4.132 18.56l-1.13.146-.487-.456.061-.746.231-.243 1.908-1.312-.006.006z"
OPENAI_ICON = "M9.205 8.658v-2.26c0-.19.072-.333.238-.428l4.543-2.616c.619-.357 1.356-.523 2.117-.523 2.854 0 4.662 2.212 4.662 4.566 0 .167 0 .357-.024.547l-4.71-2.759a.797.797 0 00-.856 0l-5.97 3.473zm10.609 8.8V12.06c0-.333-.143-.57-.429-.737l-5.97-3.473 1.95-1.118a.433.433 0 01.476 0l4.543 2.617c1.309.76 2.189 2.378 2.189 3.948 0 1.808-1.07 3.473-2.76 4.163zM7.802 12.703l-1.95-1.142c-.167-.095-.239-.238-.239-.428V5.899c0-2.545 1.95-4.472 4.591-4.472 1 0 1.927.333 2.712.928L8.23 5.067c-.285.166-.428.404-.428.737v6.898zM12 15.128l-2.795-1.57v-3.33L12 8.658l2.795 1.57v3.33L12 15.128zm1.796 7.23c-1 0-1.927-.332-2.712-.927l4.686-2.712c.285-.166.428-.404.428-.737v-6.898l1.974 1.142c.167.095.238.238.238.428v5.233c0 2.545-1.974 4.472-4.614 4.472zm-5.637-5.303l-4.544-2.617c-1.308-.761-2.188-2.378-2.188-3.948A4.482 4.482 0 014.21 6.327v5.423c0 .333.143.571.428.738l5.947 3.449-1.95 1.118a.432.432 0 01-.476 0zm-.262 3.9c-2.688 0-4.662-2.021-4.662-4.519 0-.19.024-.38.047-.57l4.686 2.71c.286.167.571.167.856 0l5.97-3.448v2.26c0 .19-.07.333-.237.428l-4.543 2.616c-.619.357-1.356.523-2.117.523zm5.899 2.83a5.947 5.947 0 005.827-4.756C22.287 18.339 24 15.84 24 13.296c0-1.665-.713-3.282-1.998-4.448.119-.5.19-.999.19-1.498 0-3.401-2.759-5.947-5.946-5.947-.642 0-1.26.095-1.88.31A5.962 5.962 0 0010.205 0a5.947 5.947 0 00-5.827 4.757C1.713 5.447 0 7.945 0 10.49c0 1.666.713 3.283 1.998 4.448-.119.5-.19 1-.19 1.499 0 3.401 2.759 5.946 5.946 5.946.642 0 1.26-.095 1.88-.309a5.96 5.96 0 004.162 1.713z"
AG_ICON = "M21.751 22.607c1.34 1.005 3.35.335 1.508-1.508C17.73 15.74 18.904 1 12.037 1 5.17 1 6.342 15.74.815 21.1c-2.01 2.009.167 2.511 1.507 1.506 5.192-3.517 4.857-9.714 9.715-9.714 4.857 0 4.522 6.197 9.714 9.715z"
DISCORD_ICON = "M20.317 4.37a19.791 19.791 0 0 0-4.885-1.515.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 0 0-5.487 0 12.64 12.64 0 0 0-.617-1.25.077.077 0 0 0-.079-.037A19.736 19.736 0 0 0 3.677 4.37a.07.07 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 0 0 .031.057 19.9 19.9 0 0 0 5.993 3.03.078.078 0 0 0 .084-.028c.462-.63.874-1.295 1.226-1.994.021-.041.001-.09-.041-.106a13.107 13.107 0 0 1-1.872-.892.077.077 0 0 1-.008-.128 10.2 10.2 0 0 0 .372-.292.074.074 0 0 1 .077-.01c3.928 1.793 8.18 1.793 12.062 0a.074.074 0 0 1 .078.01c.12.098.246.198.373.292a.077.077 0 0 1-.006.127 12.299 12.299 0 0 1-1.873.892.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 0 0 .084.028 19.839 19.839 0 0 0 6.002-3.03.077.077 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 0 0-.031-.028zM8.02 15.33c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.946 2.418-2.157 2.418z"

THEMES = {
    "dark": {
        "hi": "#f0f6fc",
        "accent": "#7dd3fc",
        "mid": "#9caac0",
        "lo": "#7b8ba3",
        "dim": "#52627a",
        "rule": "#232c3d",
        "rule_hi": "#34435e",
        "openai": "#f0f6fc",
        "shadow": "0.52",
        "glow": "0.30",
        "bar_zero": "#1d2636",
        "bar_hi": "#38bdf8",
        "bar_mid": "#1f7aa8",
        "band_bg": "#111723",
    },
    "light": {
        "hi": "#0f172a",
        "accent": "#0284c7",
        "mid": "#475569",
        "lo": "#64748b",
        "dim": "#94a3b8",
        "rule": "#dfe6ef",
        "rule_hi": "#c5d0df",
        "openai": "#0f172a",
        "shadow": "0.16",
        "glow": "0.18",
        "bar_zero": "#e6ecf3",
        "bar_hi": "#0284c7",
        "bar_mid": "#60a5fa",
        "band_bg": "#f6f8fb",
    },
}


def load_b64(name: str) -> str:
    with open(os.path.join(SPRITES_DIR, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def xml_esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def time_of_day_band(now_et: datetime) -> dict:
    h = now_et.hour
    tz_abbr = now_et.tzname() or "EST"
    clock = now_et.strftime("%H:%M")
    stamp = now_et.strftime("%b %d · %H:%M ") + tz_abbr
    if 5 <= h < 12:
        return {
            "key": "morning",
            "label": "MORNING",
            "note": "early build",
            "clock": f"{clock} {tz_abbr}",
            "stamp": stamp,
            "c0": "#F59E0B",
            "c1": "#FBBF24",
            "c2": "#38BDF8",
            "accent": "#F59E0B",
            "icon": (
                '<path d="M 1 11 L 13 11" stroke="#F59E0B" stroke-width="1.4" stroke-linecap="round"/>'
                '<path d="M 3.2 11 A 3.8 3.8 0 0 1 10.8 11" fill="none" stroke="#FBBF24" stroke-width="1.5"/>'
                '<path d="M 7 3.2 L 7 4.8 M 2.5 6.4 L 3.7 7.4 M 11.5 6.4 L 10.3 7.4" stroke="#F59E0B" stroke-width="1.3" stroke-linecap="round"/>'
            ),
        }
    if 12 <= h < 17:
        return {
            "key": "afternoon",
            "label": "AFTERNOON",
            "note": "shipping",
            "clock": f"{clock} {tz_abbr}",
            "stamp": stamp,
            "c0": "#38BDF8",
            "c1": "#0EA5E9",
            "c2": "#818CF8",
            "accent": "#38BDF8",
            "icon": (
                '<circle cx="7" cy="7" r="3" fill="none" stroke="#38BDF8" stroke-width="1.5"/>'
                '<path d="M 7 1.4 L 7 2.8 M 7 11.2 L 7 12.6 M 1.4 7 L 2.8 7 M 11.2 7 L 12.6 7 M 3.1 3.1 L 4.1 4.1 M 9.9 9.9 L 10.9 10.9 M 10.9 3.1 L 9.9 4.1 M 4.1 9.9 L 3.1 10.9" stroke="#38BDF8" stroke-width="1.25" stroke-linecap="round"/>'
            ),
        }
    if 17 <= h < 21:
        return {
            "key": "evening",
            "label": "EVENING",
            "note": "dusk session",
            "clock": f"{clock} {tz_abbr}",
            "stamp": stamp,
            "c0": "#F97316",
            "c1": "#EC4899",
            "c2": "#38BDF8",
            "accent": "#F97316",
            "icon": (
                '<path d="M 1 10.5 L 13 10.5" stroke="#EC4899" stroke-width="1.4" stroke-linecap="round"/>'
                '<path d="M 3.3 10.5 A 3.7 3.7 0 0 1 10.7 10.5" fill="none" stroke="#F97316" stroke-width="1.5"/>'
                '<circle cx="11.2" cy="4.2" r="1.1" fill="#38BDF8"/>'
            ),
        }
    return {
        "key": "night",
        "label": "LATE NIGHT",
        "note": "night owl",
        "clock": f"{clock} {tz_abbr}",
        "stamp": stamp,
        "c0": "#6366F1",
        "c1": "#818CF8",
        "c2": "#38BDF8",
        "accent": "#818CF8",
        "icon": (
            '<path d="M 10.6 8.8 A 4.4 4.4 0 1 1 5.4 2.4 A 3.4 3.4 0 0 0 10.6 8.8 Z" fill="none" stroke="#818CF8" stroke-width="1.45" stroke-linejoin="round"/>'
            '<circle cx="10.8" cy="3.6" r="0.9" fill="#38BDF8"/>'
        ),
    }


def fetch_live_stats(token: str | None) -> dict:
    fallback_path = os.path.join(ROOT, "stats.json")
    if not token:
        if os.path.exists(fallback_path):
            return json.load(open(fallback_path))
        raise RuntimeError("No GitHub token and no fallback stats.json found")

    now_year = datetime.now(timezone.utc).year
    years = list(range(2024, now_year + 1))
    year_blocks = "\n".join(
        f'    y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{ totalCommitContributions contributionCalendar {{ totalContributions }} }}'
        for y in years
    )
    query = f"""
    {{
      user(login: "{USER}") {{
        repositories(ownerAffiliations: OWNER, first: 100) {{
          totalCount
          nodes {{
            name
            isPrivate
            languages(first: 6, orderBy: {{field: SIZE, direction: DESC}}) {{
              edges {{ size node {{ name color }} }}
            }}
          }}
        }}
        contributionsCollection {{
          totalCommitContributions
          contributionCalendar {{
            totalContributions
            weeks {{
              contributionDays {{ date weekday contributionCount }}
            }}
          }}
        }}
{year_blocks}
      }}
    }}
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "ofvcode-manpage"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        u = json.loads(r.read())["data"]["user"]

    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    best_streak = 0
    run = 0
    for day in days:
        if day["contributionCount"] > 0:
            run += 1
            best_streak = max(best_streak, run)
        else:
            run = 0

    wd = [0] * 7
    for day in days:
        wd[(day["weekday"] - 1) % 7] += day["contributionCount"]

    weekly_26 = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-26:]
    last7 = sum(d["contributionCount"] for d in days[-7:])
    all_time_commits = sum(u[f"y{y}"]["totalCommitContributions"] for y in years)

    lang_bytes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    pub_repos = 0
    priv_repos = 0
    for repo in u["repositories"]["nodes"]:
        if repo["isPrivate"]:
            priv_repos += 1
        else:
            pub_repos += 1
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            lang_bytes[n] = lang_bytes.get(n, 0) + e["size"]
            lang_colors[n] = e["node"]["color"] or "#94a3b8"

    tot_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(
        [[n, round(100 * b / tot_bytes, 1), lang_colors[n]] for n, b in lang_bytes.items()],
        key=lambda x: -x[1],
    )[:4]

    # Fetch recent public commits (filtering out automated profile stats sync commits)
    H = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json", "User-Agent": "ofvcode-manpage"}
    req_r = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=10", headers=H)
    pub_list = [r for r in json.loads(urllib.request.urlopen(req_r, timeout=15).read()) if not r["private"]]
    recent = []
    for r in pub_list:
        try:
            req_c = urllib.request.Request(f"https://api.github.com/repos/{USER}/{r['name']}/commits?per_page=5", headers=H)
            cs = json.loads(urllib.request.urlopen(req_c, timeout=15).read())
            for c in cs:
                msg = c["commit"]["message"].splitlines()[0].strip()
                if msg.startswith("chore(stats):") or msg.startswith("auto:"):
                    continue
                recent.append({
                    "date": c["commit"]["author"]["date"],
                    "sha": c["sha"][:7],
                    "repo": r["name"],
                    "msg": msg,
                })
                break  # 1 latest meaningful commit per public repo so feed stays diverse!
        except Exception:
            pass
    recent.sort(key=lambda x: x["date"], reverse=True)

    stats = {
        "year": now_year,
        "all_time_commits": all_time_commits,
        "commits": cc["totalCommitContributions"],
        "total_repos": u["repositories"]["totalCount"],
        "pub_repos": pub_repos,
        "priv_repos": priv_repos,
        "best_streak": best_streak,
        "last7": last7,
        "top_langs": top_langs,
        "weekly_26": weekly_26,
        "weekday_mon_sun": wd,
        "recent_commits": recent[:3],
    }
    with open(fallback_path, "w") as f:
        json.dump(stats, f, indent=2)
    return stats


def shorten_repo(name: str) -> str:
    if name == "EZ-Terminal-File-Viewer":
        return "ez-fv"
    return name[:14]


def shorten_msg(msg: str, limit: int = 34) -> str:
    return msg if len(msg) <= limit else msg[: limit - 1].rstrip() + "…"


def lang_bar_svg(top_langs, x: float, y: float, width: float, height: float = 3.0) -> str:
    tot = sum(p for _, p, _ in top_langs) or 100.0
    gap = 2.0
    usable = width - gap * (len(top_langs) - 1)
    parts = []
    cur = x
    for name, pct, color in top_langs:
        w = max(4.0, usable * (pct / tot))
        c = "#7b8ba3" if name == "C" else color
        parts.append(f'<rect x="{cur:.1f}" y="{y:.1f}" width="{w:.1f}" height="{height}" fill="{c}"/>')
        cur += w + gap
    return "".join(parts)


def lang_legend_svg(top_langs, x: float, y: float, t: dict) -> str:
    parts = []
    cur = x
    for name, pct, color in top_langs:
        c = "#7b8ba3" if name == "C" else color
        parts.append(f'<rect x="{cur:.1f}" y="{y - 6.5:.1f}" width="6" height="6" fill="{c}"/>')
        parts.append(f'<text x="{cur + 10:.1f}" y="{y:.1f}" class="mono" font-size="10.5" fill="{t["mid"]}">{xml_esc(name)} <tspan fill="{t["lo"]}">{round(pct)}%</tspan></text>')
        cur += 136 if name == "TypeScript" else 112
    return "".join(parts)


def weekly_bars_svg(vals, x: float, y: float, width: float, height: float, t: dict) -> str:
    n = len(vals)
    mx = max(vals) or 1
    step = width / n
    bw = max(2.2, step - 2.0)
    parts = []
    for i, v in enumerate(vals):
        bx = x + i * step
        if v == 0:
            bh = 2.5
            fill = t["bar_zero"]
        else:
            bh = max(5.0, (v / mx) * height)
            fill = t["bar_hi"] if v >= mx * 0.5 else t["bar_mid"]
        by = y + height - bh
        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{fill}"/>')
    return "".join(parts)


def weekday_bars_svg(wd, x: float, y: float, width: float, height: float, t: dict) -> str:
    labels = ["M", "T", "W", "T", "F", "S", "S"]
    mx = max(wd) or 1
    step = width / 7
    bw = step - 5.0
    parts = []
    for i, (lab, v) in enumerate(zip(labels, wd)):
        bx = x + i * step + 2.5
        bh = max(3.0, (v / mx) * height) if v > 0 else 2.5
        fill = t["bar_hi"] if v == mx else (t["bar_mid"] if v > 0 else t["bar_zero"])
        by = y + height - bh
        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{fill}"/>')
        parts.append(f'<text x="{bx + bw/2:.1f}" y="{y + height + 13:.1f}" text-anchor="middle" class="mono" font-size="9.5" fill="{t["hi"] if v == mx else t["dim"]}">{lab}</text>')
    return "".join(parts)


def build_manpage_svg(mode: str, stats: dict, tod: dict, sprites: dict) -> str:
    t = THEMES[mode]
    recent_rows = []
    for idx, c in enumerate(stats["recent_commits"][:3]):
        ry = idx * 21
        sha = xml_esc(c["sha"])
        repo = xml_esc(shorten_repo(c["repo"]))
        msg = xml_esc(shorten_msg(c["msg"], 35))
        recent_rows.append(
            f'<text x="0" y="{ry}" class="mono" font-size="11.5" fill="{t["accent"]}">{sha}</text>'
            f'<text x="64" y="{ry}" class="mono" font-size="11.5" font-weight="600" fill="{t["hi"]}">{repo}</text>'
            f'<text x="184" y="{ry}" class="mono" font-size="11.5" fill="{t["mid"]}">{msg}</text>'
        )
    recent_svg = "\n      ".join(recent_rows)

    pub = stats["pub_repos"]
    priv = stats["priv_repos"]
    repo_detail = f"({pub} public / {priv} private · best streak {stats['best_streak']}d)" if priv > 0 else f"(public · best streak {stats['best_streak']}d)"
    day_names = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    wd_vals = stats["weekday_mon_sun"]
    peak_day = day_names[wd_vals.index(max(wd_vals))] if any(wd_vals) else "—"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 642" width="900" height="642" role="img" aria-label="OFVCODE(1) — hash (@ofvcode) profile">
  <defs>
    <clipPath id="globe-clip">
      <rect x="0" y="0" width="44" height="44"/>
    </clipPath>
    <linearGradient id="tod-band" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{tod['c0']}"/>
      <stop offset="52%" stop-color="{tod['c1']}"/>
      <stop offset="100%" stop-color="{tod['c2']}"/>
    </linearGradient>
    <linearGradient id="tod-wash" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{tod['c0']}" stop-opacity="0.14"/>
      <stop offset="38%" stop-color="{tod['c1']}" stop-opacity="0.06"/>
      <stop offset="75%" stop-color="{tod['c2']}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{tod['c2']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="name-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['hi']}"/>
      <stop offset="68%" stop-color="{t['hi']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="ag-h" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00B95C"/>
      <stop offset="35%" stop-color="#FFE432"/>
      <stop offset="68%" stop-color="#FC413D"/>
      <stop offset="100%" stop-color="#3186FF"/>
    </linearGradient>
    <linearGradient id="ag-icon" x1="0.1" y1="0.95" x2="0.85" y2="0.05">
      <stop offset="0%" stop-color="#00B95C"/>
      <stop offset="36%" stop-color="#3186FF"/>
      <stop offset="68%" stop-color="#FFE432"/>
      <stop offset="100%" stop-color="#FC413D"/>
    </linearGradient>
    <radialGradient id="g-claude" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#D97757" stop-opacity="{t['glow']}"/>
      <stop offset="55%" stop-color="#F97316" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#D97757" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g-codex" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#10A37F" stop-opacity="{t['glow']}"/>
      <stop offset="55%" stop-color="#38BDF8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#10A37F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g-ag" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#3186FF" stop-opacity="{t['glow']}"/>
      <stop offset="52%" stop-color="#00B95C" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#3186FF" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#000000" stop-opacity="{t['shadow']}"/>
      <stop offset="65%" stop-color="#000000" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <filter id="drop" x="-18%" y="-18%" width="136%" height="145%">
      <feDropShadow dx="0" dy="7" stdDeviation="6.5" flood-color="#000000" flood-opacity="{t['shadow']}"/>
    </filter>
    <filter id="drop-sm" x="-20%" y="-20%" width="140%" height="145%">
      <feDropShadow dx="0" dy="5" stdDeviation="4.5" flood-color="#000000" flood-opacity="{t['shadow']}"/>
    </filter>
  </defs>

  <style><![CDATA[
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "SF Pro Display", Inter, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: "JetBrains Mono", "SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}

    .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulseR 2.6s cubic-bezier(0.22,1,0.36,1) infinite; }}
    @keyframes pulseR {{ 0% {{ transform: scale(1); opacity: 0.65; }} 70%, 100% {{ transform: scale(2.5); opacity: 0; }} }}

    .j-head {{ transform-box: fill-box; transform-origin: 50% 88%; animation: jHead 2.4s ease-in-out infinite; }}
    @keyframes jHead {{
      0%, 100% {{ transform: translate(0, 0) rotate(-1.5deg); }}
      25% {{ transform: translate(1.5px, 2.8px) rotate(1.8deg); }}
      50% {{ transform: translate(-1px, 0.4px) rotate(-2.2deg); }}
      75% {{ transform: translate(1px, 2.5px) rotate(1.2deg); }}
    }}
    .j-cap {{ transform-box: fill-box; transform-origin: 55% 75%; animation: jCap 2.4s ease-in-out -0.18s infinite; }}
    @keyframes jCap {{
      0%, 100% {{ transform: translate(0, 0) rotate(-2.2deg); }}
      25% {{ transform: translate(0.5px, 2px) rotate(2.4deg); }}
      50% {{ transform: translate(-0.8px, -0.7px) rotate(-2.8deg); }}
      75% {{ transform: translate(0.7px, 1.8px) rotate(1.8deg); }}
    }}
    .j-eyes {{ animation: jScan 6s ease-in-out infinite; }}
    @keyframes jScan {{
      0%, 16% {{ transform: translate(-2px, 1.4px); }}
      26%, 46% {{ transform: translate(2.2px, 1.7px); }}
      56%, 72% {{ transform: translate(-1.5px, 0.7px); }}
      82%, 100% {{ transform: translate(-2px, 1.4px); }}
    }}
    .e-open {{ animation: eOpen 4.2s linear infinite; }}
    .e-shut {{ animation: eShut 4.2s linear infinite; }}
    @keyframes eOpen {{ 0%, 91%, 96%, 100% {{ opacity: 1; }} 92.5%, 94.5% {{ opacity: 0; }} }}
    @keyframes eShut {{ 0%, 91%, 96%, 100% {{ opacity: 0; }} 92.5%, 94.5% {{ opacity: 1; }} }}

    .h-l {{ animation: hBob 0.36s ease-in-out infinite; }}
    .h-r {{ animation: hBob 0.36s ease-in-out -0.18s infinite; }}
    @keyframes hBob {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(6px); }} }}

    .s1 {{ transform-box: fill-box; transform-origin: center; animation: sOne 12s cubic-bezier(0.22,1,0.36,1) infinite; }}
    .s2 {{ transform-box: fill-box; transform-origin: center; animation: sTwo 12s cubic-bezier(0.22,1,0.36,1) infinite; }}
    .s3 {{ transform-box: fill-box; transform-origin: center; animation: sThree 12s cubic-bezier(0.22,1,0.36,1) infinite; }}
    @keyframes sOne {{
      0%, 29% {{ opacity: 1; transform: translateY(0) scale(1); }}
      33.5% {{ opacity: 0; transform: translateY(5px) scale(0.95); }}
      95.5% {{ opacity: 0; transform: translateY(-5px) scale(0.95); }}
      100% {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    @keyframes sTwo {{
      0%, 29% {{ opacity: 0; transform: translateY(-5px) scale(0.95); }}
      33.5%, 62.5% {{ opacity: 1; transform: translateY(0) scale(1); }}
      67%, 100% {{ opacity: 0; transform: translateY(5px) scale(0.95); }}
    }}
    @keyframes sThree {{
      0%, 62.5% {{ opacity: 0; transform: translateY(-5px) scale(0.95); }}
      67%, 95.5% {{ opacity: 1; transform: translateY(0) scale(1); }}
      100% {{ opacity: 0; transform: translateY(5px) scale(0.95); }}
    }}

    .f1 {{ animation: fOne 12s ease-in-out infinite; }}
    .f2 {{ animation: fTwo 12s ease-in-out infinite; }}
    .f3 {{ animation: fThree 12s ease-in-out infinite; }}
    @keyframes fOne   {{ 0%, 29%, 100% {{ opacity: 1; }} 33.5%, 95.5% {{ opacity: 0; }} }}
    @keyframes fTwo   {{ 0%, 29%, 67%, 100% {{ opacity: 0; }} 33.5%, 62.5% {{ opacity: 1; }} }}
    @keyframes fThree {{ 0%, 62.5%, 100% {{ opacity: 0; }} 67%, 95.5% {{ opacity: 1; }} }}

    .b1 {{ animation: bOne 12s ease-in-out infinite; }}
    .b2 {{ animation: bTwo 12s ease-in-out infinite; }}
    .b3 {{ animation: bThree 12s ease-in-out infinite; }}
    @keyframes bOne   {{ 0%, 29%, 100% {{ opacity: 1; }} 33.5%, 95.5% {{ opacity: 0.18; }} }}
    @keyframes bTwo   {{ 0%, 29%, 67%, 100% {{ opacity: 0.18; }} 33.5%, 62.5% {{ opacity: 1; }} }}
    @keyframes bThree {{ 0%, 62.5%, 100% {{ opacity: 0.18; }} 67%, 95.5% {{ opacity: 1; }} }}

    .fl1 {{ animation: flt 4.2s ease-in-out infinite; }}
    .fl2 {{ animation: flt 4.2s ease-in-out -1.4s infinite; }}
    .fl3 {{ animation: flt 4.2s ease-in-out -2.8s infinite; }}
    @keyframes flt {{ 0%, 100% {{ transform: translateY(0) rotate(-1.1deg); }} 50% {{ transform: translateY(-5px) rotate(1.1deg); }} }}

    /* Seamless 24-frame 360-degree Three.js Day/Night globe rotation */
    .globe-reel {{
      animation: globeSpin 3.6s steps(24, end) infinite;
    }}
    @keyframes globeSpin {{
      from {{ transform: translateX(0px); }}
      to   {{ transform: translateX(-1056px); }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      .pulse, .j-head, .j-cap, .j-eyes, .e-open, .e-shut, .h-l, .h-r, .fl1, .fl2, .fl3, .globe-reel {{ animation: none; }}
    }}
  ]]></style>

  <!-- LIVE TIME-OF-DAY HORIZON BAND + 3D DAY/NIGHT SPINNING CARTOON GLOBE -->
  <rect x="8" y="2" width="884" height="48" fill="url(#tod-wash)"/>
  <rect x="8" y="0" width="884" height="2" fill="url(#tod-band)"/>
  <line x1="8" y1="50" x2="892" y2="50" stroke="{t['rule']}" stroke-width="1"/>

  <!-- 24-frame Three.js Day/Night Cartoon Globe -->
  <g transform="translate(14, 4)" filter="url(#drop-sm)">
    <g clip-path="url(#globe-clip)">
      <image class="globe-reel" href="{sprites['globe']}" x="0" y="0" width="1056" height="44" preserveAspectRatio="none"/>
    </g>
  </g>

  <g transform="translate(68, 22)">
    <g transform="translate(0, -10.5) scale(0.95)">
      {tod['icon']}
    </g>
    <text x="19" y="0" class="mono" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{tod['accent']}">{tod['label']}</text>
    <text x="132" y="0" class="mono" font-size="11" fill="{t['hi']}">{tod['clock']}</text>
    <text x="208" y="0" class="mono" font-size="11" fill="{t['mid']}">·  {tod['note']}</text>
    <text x="0" y="16" class="mono" font-size="9.5" letter-spacing="0.9" fill="{t['dim']}">DAY / NIGHT · AMERICA/NEW_YORK</text>
  </g>

  <text x="515" y="29" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="1.8" fill="{t['lo']}">GENERAL COMMANDS MANUAL</text>

  <circle class="pulse" cx="802" cy="25" r="3.2" fill="{tod['accent']}"/>
  <circle cx="802" cy="25" r="2.8" fill="{tod['accent']}"/>
  <text x="890" y="29" text-anchor="end" class="mono" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t['hi']}">OFVCODE(1)</text>

  <!-- LEFT MANPAGE COLUMN -->
  <g transform="translate(8, 80)">
    <text x="0" y="0" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">NAME</text>
    <text x="18" y="34" class="sans" font-size="38" font-weight="780" letter-spacing="-1.6" fill="url(#name-grad)">hash</text>
    <text x="114" y="32" class="mono" font-size="14" fill="{t['mid']}">— professional vibecoder</text>

    <text x="0" y="68" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">DESCRIPTION</text>
    <text x="18" y="91" class="sans" font-size="14.8" fill="{t['mid']}">CS student building web apps, Linux tooling, and AI agents.</text>

    <text x="0" y="124" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">ENVIRONMENT</text>
    <text x="18" y="145" class="mono" font-size="12" fill="{t['lo']}">WM=<tspan fill="{t['hi']}" font-weight="600">dwm</tspan>   TERM=<tspan fill="{t['hi']}" font-weight="600">kitty</tspan>   OS=<tspan fill="{t['hi']}" font-weight="600">linux</tspan>   HARNESS=<tspan fill="{t['hi']}" font-weight="600">hermes</tspan></text>

    <!-- AI TOOLS TABLE -->
    <text x="0" y="182" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">AI TOOLS</text>
    <line x1="18" y1="192" x2="548" y2="192" stroke="{t['rule']}" stroke-width="1"/>

    <g transform="translate(18, 217)">
      <text x="0" y="0" class="mono" font-size="11.5" fill="{t['dim']}">01</text>
      <g transform="translate(26, -13) scale(0.72)"><path d="{CLAUDE_ICON}" fill="#D97757" fill-rule="nonzero"/></g>
      <text x="52" y="0" class="sans" font-size="15.5" font-weight="700" fill="{t['hi']}">Claude</text>
      <text x="166" y="0" class="mono" font-size="12" fill="{t['lo']}">anthropic</text>
      <text x="262" y="0" class="mono" font-size="12" fill="{t['mid']}">reasoning &amp; shipping</text>
      <circle class="f1" cx="518" cy="-4" r="3.5" fill="#D97757"/>
    </g>
    <line x1="18" y1="231" x2="548" y2="231" stroke="{t['rule']}" stroke-width="1" stroke-dasharray="2 3"/>

    <g transform="translate(18, 255)">
      <text x="0" y="0" class="mono" font-size="11.5" fill="{t['dim']}">02</text>
      <g transform="translate(26, -13) scale(0.72)"><path d="{OPENAI_ICON}" fill="{t['openai']}" fill-rule="evenodd"/></g>
      <text x="52" y="0" class="sans" font-size="15.5" font-weight="700" fill="{t['hi']}">Codex</text>
      <text x="166" y="0" class="mono" font-size="12" fill="{t['lo']}">openai</text>
      <text x="262" y="0" class="mono" font-size="12" fill="{t['mid']}">terminal &amp; refactors</text>
      <circle class="f2" cx="518" cy="-4" r="3.5" fill="#10A37F"/>
    </g>
    <line x1="18" y1="269" x2="548" y2="269" stroke="{t['rule']}" stroke-width="1" stroke-dasharray="2 3"/>

    <g transform="translate(18, 293)">
      <text x="0" y="0" class="mono" font-size="11.5" fill="{t['dim']}">03</text>
      <g transform="translate(26, -13) scale(0.72)"><path d="{AG_ICON}" fill="url(#ag-icon)"/></g>
      <text x="52" y="0" class="sans" font-size="15.5" font-weight="700" fill="{t['hi']}">Antigravity</text>
      <text x="166" y="0" class="mono" font-size="12" fill="{t['lo']}">google</text>
      <text x="262" y="0" class="mono" font-size="12" fill="{t['mid']}">autonomous agents</text>
      <circle class="f3" cx="518" cy="-4" r="3.5" fill="#3186FF"/>
    </g>
    <line x1="18" y1="308" x2="548" y2="308" stroke="{t['rule']}" stroke-width="1"/>

    <!-- TELEMETRY -->
    <text x="0" y="342" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">TELEMETRY</text>
    <g transform="translate(18, 364)">
      <text x="0" y="0" class="mono" font-size="12.5" fill="{t['mid']}">commits <tspan fill="{t['hi']}" font-weight="700">{stats['all_time_commits']}</tspan> <tspan fill="{t['lo']}">({stats['commits']} in {stats['year']}, +{stats['last7']} last 7d)</tspan></text>
      <text x="0" y="21" class="mono" font-size="12.5" fill="{t['mid']}">repos   <tspan fill="{t['hi']}" font-weight="700">{stats['total_repos']}</tspan> <tspan fill="{t['lo']}">{xml_esc(repo_detail)}</tspan></text>
      {lang_bar_svg(stats['top_langs'], 0, 34, 530, 3)}
      {lang_legend_svg(stats['top_langs'], 0, 53, t)}
    </g>

    <!-- RECENT COMMITS -->
    <text x="0" y="452" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">RECENT</text>
    <g transform="translate(18, 474)">
      {recent_svg}
    </g>
  </g>

  <!-- Vertical Architectural Divider -->
  <line x1="582" y1="70" x2="582" y2="606" stroke="{t['rule']}" stroke-width="1"/>

  <!-- RIGHT STAGE: CROSSHAIR JORD + 3 MINI LAPTOPS + DUAL CHARTS -->
  <g stroke="{t['rule_hi']}" stroke-width="1.2">
    <path d="M 604 78 L 614 78 M 609 73 L 609 83"/>
    <path d="M 876 78 L 886 78 M 881 73 L 881 83"/>
    <path d="M 604 320 L 614 320 M 609 315 L 609 325"/>
    <path d="M 876 320 L 886 320 M 881 315 L 881 325"/>
  </g>

  <g transform="translate(745, 206) scale(0.92)">
    <ellipse class="f1" cx="0" cy="-10" rx="156" ry="114" fill="url(#g-claude)"/>
    <ellipse class="f2" cx="0" cy="-10" rx="156" ry="114" fill="url(#g-codex)"/>
    <ellipse class="f3" cx="0" cy="-10" rx="156" ry="114" fill="url(#g-ag)"/>
    <ellipse cx="0" cy="82" rx="88" ry="14" fill="url(#sh)"/>
    <g class="j-head">
      <image href="{sprites['head']}" x="-52.4" y="-98" width="120.8" height="99.8" preserveAspectRatio="xMidYMid meet"/>
      <g class="e-open">
        <g class="j-eyes">
          <rect x="-3.9" y="-49.8" width="8.8" height="15.6" rx="4.4" fill="#1b1f27"/>
          <circle cx="-0.8" cy="-45.8" r="1.7" fill="#ffffff"/>
          <rect x="13.0" y="-49.8" width="8.8" height="15.6" rx="4.4" fill="#1b1f27"/>
          <circle cx="16.1" cy="-45.8" r="1.7" fill="#ffffff"/>
        </g>
      </g>
      <g class="e-shut">
        <path d="M -7.5 -42.5 Q 0.5 -49.0 8.5 -42.5" fill="none" stroke="#1b1f27" stroke-width="3.2" stroke-linecap="round"/>
        <path d="M 10.5 -42.5 Q 18.5 -49.0 26.5 -42.5" fill="none" stroke="#1b1f27" stroke-width="3.2" stroke-linecap="round"/>
      </g>
      <g class="j-cap">
        <image href="{sprites['cap']}" x="-60.5" y="-130.5" width="118.0" height="65.6" preserveAspectRatio="xMidYMid meet"/>
      </g>
    </g>
    <g class="h-l">
      <image href="{sprites['fingers']}" x="-97" y="4" width="43" height="37" preserveAspectRatio="xMidYMid meet"/>
    </g>
    <g class="h-r">
      <g transform="translate(72, 4) scale(-1, 1)">
        <image href="{sprites['fingers']}" x="0" y="0" width="43" height="37" preserveAspectRatio="xMidYMid meet"/>
      </g>
    </g>
    <g filter="url(#drop)">
      <g class="s1"><image href="{sprites['claude']}" x="-82" y="-42" width="164" height="131" preserveAspectRatio="xMidYMid meet"/></g>
      <g class="s2"><image href="{sprites['openai']}" x="-82" y="-62" width="164" height="158" preserveAspectRatio="xMidYMid meet"/></g>
      <g class="s3"><image href="{sprites['antigravity']}" x="-82" y="-62" width="164" height="158" preserveAspectRatio="xMidYMid meet"/></g>
    </g>
    <g transform="translate(-38, 102)">
      <rect class="b1" x="0" y="0" width="22" height="2" fill="#D97757"/>
      <rect class="b2" x="27" y="0" width="22" height="2" fill="#10A37F"/>
      <rect class="b3" x="54" y="0" width="22" height="2" fill="url(#ag-h)"/>
    </g>
  </g>

  <!-- Mini 3-Laptop Shelf -->
  <g transform="translate(612, 340)">
    <g class="fl1" filter="url(#drop-sm)"><image href="{sprites['claude']}" x="6" y="10" width="76" height="61" preserveAspectRatio="xMidYMid meet"/></g>
    <g class="fl2" filter="url(#drop-sm)"><image href="{sprites['openai']}" x="96" y="1" width="76" height="73" preserveAspectRatio="xMidYMid meet"/></g>
    <g class="fl3" filter="url(#drop-sm)"><image href="{sprites['antigravity']}" x="186" y="1" width="76" height="73" preserveAspectRatio="xMidYMid meet"/></g>
  </g>

  <!-- 26-Week Commit Pulse -->
  <g transform="translate(606, 438)">
    <text x="0" y="10" class="mono" font-size="10" letter-spacing="1.4" fill="{t['lo']}">COMMITS · 26W</text>
    <text x="278" y="10" text-anchor="end" class="mono" font-size="10" fill="{t['accent']}">+{stats['last7']} this wk</text>
    {weekly_bars_svg(stats['weekly_26'], 0, 18, 278, 34, t)}
    <line x1="0" y1="56" x2="278" y2="56" stroke="{t['rule']}" stroke-width="1"/>
  </g>

  <!-- Weekday Cadence Histogram (M T W T F S S) -->
  <g transform="translate(606, 514)">
    <text x="0" y="10" class="mono" font-size="10" letter-spacing="1.4" fill="{t['lo']}">CADENCE · MON–SUN</text>
    <text x="278" y="10" text-anchor="end" class="mono" font-size="10" fill="{t['dim']}">peak {peak_day}</text>
    {weekday_bars_svg(stats['weekday_mon_sun'], 0, 18, 278, 36, t)}
  </g>

  <!-- Manpage Footer -->
  <line x1="8" y1="616" x2="892" y2="616" stroke="{t['rule']}" stroke-width="1"/>
  <text x="8" y="634" class="mono" font-size="10.5" fill="{t['dim']}">linux · web · agents</text>
  <text x="450" y="634" text-anchor="middle" class="mono" font-size="10.5" fill="{t['dim']}">UPDATED {tod['stamp'].upper()}</text>
  <text x="892" y="634" text-anchor="end" class="mono" font-size="10.5" fill="{t['dim']}">hash — @ofvcode</text>
</svg>
'''


def build_link_svg(mode: str, label: str, width: int, with_discord: bool = False) -> str:
    t = THEMES[mode]
    tx = 24 if with_discord else 2
    ax = width - 16
    icon = (
        f'<g transform="translate(2, 4.5) scale(0.68)"><path d="{DISCORD_ICON}" fill="#5865F2"/></g>'
        if with_discord
        else ""
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 26" width="{width}" height="26" role="img" aria-label="{xml_esc(label)}">
  <style><![CDATA[.mono {{ font-family: "JetBrains Mono", "SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}]]></style>
  {icon}
  <text x="{tx}" y="17" class="mono" font-size="12.5" font-weight="600" fill="{t['hi']}">{xml_esc(label)}</text>
  <path d="M {ax} 16 L {ax+6.5} 9.5 M {ax+1.5} 9.5 L {ax+6.5} 9.5 L {ax+6.5} 14.5" fill="none" stroke="{t['lo']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="2" y1="24" x2="{width - 6}" y2="24" stroke="{t['rule']}" stroke-width="1"/>
</svg>
'''


def main():
    token = os.environ.get("GH_STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token and os.path.exists("/home/ubuntu/.hermes/secrets/github-ofvcode.env"):
        token = open("/home/ubuntu/.hermes/secrets/github-ofvcode.env").read().strip().split("=", 1)[1]

    stats = fetch_live_stats(token)

    # Allow previewing a specific hour via env var FORCE_HOUR (0-23)
    now_et = datetime.now(TZ)
    if os.environ.get("FORCE_HOUR"):
        now_et = now_et.replace(hour=int(os.environ["FORCE_HOUR"]), minute=15)
    tod = time_of_day_band(now_et)

    sprites = {
        "head": load_b64("head.png"),
        "cap": load_b64("cap.png"),
        "fingers": load_b64("fingers.png"),
        "claude": load_b64("claude.png"),
        "openai": load_b64("openai.png"),
        "antigravity": load_b64("antigravity.png"),
        "globe": load_b64("globe-strip.png"),
    }

    suffix = os.environ.get("OUT_SUFFIX", "")
    for mode in ("dark", "light"):
        svg = build_manpage_svg(mode, stats, tod, sprites)
        ET.fromstring(svg)
        out_path = os.path.join(ASSETS_DIR, f"manpage-{mode}{suffix}.svg")
        with open(out_path, "w") as f:
            f.write(svg)
        print(f"OK {os.path.basename(out_path)} ({os.path.getsize(out_path)//1024} KB) [{tod['label']} {tod['clock']}]")

        if not suffix:
            links = [
                ("link-discord", "discord(1)", 122, True),
                ("link-dwm", "dwm-config(1)", 128, False),
                ("link-ezfv", "ez-fv(1)", 86, False),
                ("link-webdev", "web-dev-setup(1)", 152, False),
            ]
            for fname, lbl, w, is_disc in links:
                lsvg = build_link_svg(mode, lbl, w, with_discord=is_disc)
                ET.fromstring(lsvg)
                with open(os.path.join(ASSETS_DIR, f"{fname}-{mode}.svg"), "w") as f:
                    f.write(lsvg)


if __name__ == "__main__":
    main()
