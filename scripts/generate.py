#!/usr/bin/env python3
"""Generate the OFVCODE(1) Cozy Bookshelf Study + Cookout Window SVGs (dark + light).

Automatically adapts the window sky (sunlit day, twilight dusk, starry night),
sunbeams vs glowing desk lamp, time-of-day band, commit telemetry, language bar,
weekday cadence, and recent commits.
"""
import base64
import json
import os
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
        "mid": "#cbd5e1",
        "lo": "#94a3b8",
        "dim": "#64748b",
        "rule": "#232c3d",
        "openai": "#f0f6fc",
        "bar_zero": "#1d2636",
        "bar_hi": "#38bdf8",
        "bar_mid": "#1f7aa8",
        "shelf_b0": "#111521",
        "shelf_b1": "#0b0f18",
        "wall_day0": "#182134",
        "wall_day1": "#111827",
        "wall_eve0": "#131826",
        "wall_eve1": "#0d111c",
        "link_hi": "#f0f6fc",
        "link_lo": "#7b8ba3",
        "link_rule": "#232c3d",
    },
    "light": {
        "hi": "#f8fafc",
        "accent": "#7dd3fc",
        "mid": "#cbd5e1",
        "lo": "#94a3b8",
        "dim": "#64748b",
        "rule": "#cbd5e1",
        "openai": "#f8fafc",
        "bar_zero": "#1e293b",
        "bar_hi": "#38bdf8",
        "bar_mid": "#2563eb",
        "shelf_b0": "#131826",
        "shelf_b1": "#0d121d",
        "wall_day0": "#e2e8f0",
        "wall_day1": "#cbd5e1",
        "wall_eve0": "#cbd5e1",
        "wall_eve1": "#94a3b8",
        "link_hi": "#0f172a",
        "link_lo": "#64748b",
        "link_rule": "#cbd5e1",
    },
}


def load_b64(name: str, mime: str = "image/png") -> str:
    with open(os.path.join(SPRITES_DIR, name), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


def xml_esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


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
            "sky": "sky_sun",
            "lamp": False,
            "dusk_grass": False,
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
            "sky": "sky_sun",
            "lamp": False,
            "dusk_grass": False,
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
            "sky": "sky_dusk",
            "lamp": True,
            "dusk_grass": True,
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
        "sky": "sky_night",
        "lamp": True,
        "dusk_grass": True,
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
                recent.append({"date": c["commit"]["author"]["date"], "sha": c["sha"][:7], "repo": r["name"], "msg": msg})
                break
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
    return "ez-fv" if name == "EZ-Terminal-File-Viewer" else name[:14]


def shorten_msg(msg: str, limit: int = 29) -> str:
    return msg if len(msg) <= limit else msg[: limit - 1].rstrip() + "…"


def lang_bar_svg(top_langs, x: float, y: float, width: float, height: float = 3.5) -> str:
    tot = sum(p for _, p, _ in top_langs) or 100.0
    gap = 2.0
    usable = width - gap * (len(top_langs) - 1)
    parts, cur = [], x
    for name, pct, color in top_langs:
        w = max(4.0, usable * (pct / tot))
        c = "#7b8ba3" if name == "C" else color
        parts.append(f'<rect x="{cur:.1f}" y="{y:.1f}" width="{w:.1f}" height="{height}" fill="{c}"/>')
        cur += w + gap
    return "".join(parts)


def lang_legend_svg(top_langs, x: float, y: float, t: dict) -> str:
    parts, cur = [], x
    for name, pct, color in top_langs:
        c = "#7b8ba3" if name == "C" else color
        parts.append(f'<rect x="{cur:.1f}" y="{y - 6.5:.1f}" width="6" height="6" fill="{c}"/>')
        parts.append(f'<text x="{cur + 10:.1f}" y="{y:.1f}" class="mono" font-size="10.5" fill="{t["mid"]}">{xml_esc(name)} <tspan fill="{t["lo"]}">{round(pct)}%</tspan></text>')
        cur += 126 if name == "TypeScript" else 104
    return "".join(parts)


def weekly_bars_svg(vals, x: float, y: float, width: float, height: float, t: dict) -> str:
    n = len(vals)
    mx = max(vals) or 1
    step = width / n
    bw = max(2.2, step - 2.0)
    parts = []
    for i, v in enumerate(vals):
        bx = x + i * step
        bh = 2.5 if v == 0 else max(4.5, (v / mx) * height)
        fill = t["bar_zero"] if v == 0 else (t["bar_hi"] if v >= mx * 0.5 else t["bar_mid"])
        parts.append(f'<rect x="{bx:.1f}" y="{y + height - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{fill}"/>')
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
        parts.append(f'<rect x="{bx:.1f}" y="{y + height - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{fill}"/>')
        parts.append(f'<text x="{bx + bw/2:.1f}" y="{y + height + 12:.1f}" text-anchor="middle" class="mono" font-size="9.5" fill="{t["hi"] if v == mx else t["dim"]}">{lab}</text>')
    return "".join(parts)


def puffle_on_grass(img_uri: str, w: float, look_x: float = 0.0, hop_cls: str = "pf-hop-a", sh_cls: str = "pf-sh-a") -> str:
    h = w * (248.0 / 300.0)
    pw = max(2.0, w * 0.082)
    ph = max(3.3, h * 0.17)
    gl = max(0.75, pw * 0.34)
    x0, y0 = -w / 2.0, -h
    lx = x0 + w * 0.438 - pw / 2 + look_x
    rx = x0 + w * 0.578 - pw / 2 + look_x
    ey = y0 + h * 0.56 - ph / 2
    return f'''
      <ellipse class="{sh_cls}" cx="0" cy="-1" rx="{w*0.44:.1f}" ry="{w*0.13:.1f}" fill="#0a2914" opacity="0.46"/>
      <g class="{hop_cls}">
        <image href="{img_uri}" x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid meet"/>
        <rect x="{lx:.1f}" y="{ey:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{pw/2:.1f}" fill="#1b1f27"/>
        <circle cx="{lx + pw*0.32:.1f}" cy="{ey + ph*0.26:.1f}" r="{gl:.1f}" fill="#ffffff"/>
        <rect x="{rx:.1f}" y="{ey:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{pw/2:.1f}" fill="#1b1f27"/>
        <circle cx="{rx + pw*0.32:.1f}" cy="{ey + ph*0.26:.1f}" r="{gl:.1f}" fill="#ffffff"/>
      </g>
    '''


def kettle_grill(x: float, y: float, scale: float = 0.68) -> str:
    return f'''
    <g transform="translate({x}, {y}) scale({scale})">
      <ellipse cx="0" cy="24" rx="22" ry="6" fill="#0a2914" opacity="0.42"/>
      <g class="smoke-1">
        <path d="M -2 -18 C -10 -28, 6 -34, -2 -46" fill="none" stroke="#f8fafc" stroke-width="4" stroke-linecap="round" opacity="0.72"/>
        <circle cx="-3" cy="-49" r="5" fill="#f8fafc" opacity="0.65"/>
      </g>
      <g class="smoke-2">
        <path d="M 6 -16 C 14 -26, -2 -34, 8 -46" fill="none" stroke="#f8fafc" stroke-width="3.5" stroke-linecap="round" opacity="0.68"/>
        <circle cx="9" cy="-50" r="4.2" fill="#f8fafc" opacity="0.58"/>
      </g>
      <line x1="-10" y1="6" x2="-15" y2="23" stroke="#111827" stroke-width="3.2" stroke-linecap="round"/>
      <line x1="0" y1="7" x2="0" y2="24" stroke="#111827" stroke-width="3.2" stroke-linecap="round"/>
      <line x1="10" y1="6" x2="15" y2="23" stroke="#111827" stroke-width="3.2" stroke-linecap="round"/>
      <circle cx="15" cy="23" r="3.4" fill="#cbd5e1" stroke="#111827" stroke-width="1.8"/>
      <path d="M -20 -6 A 20 18 0 0 0 20 -6 Z" fill="#dc2626" stroke="#111827" stroke-width="2.6" stroke-linejoin="round"/>
      <ellipse cx="0" cy="-6" rx="18" ry="4.5" fill="#1f2937" stroke="#111827" stroke-width="2"/>
      <ellipse cx="0" cy="-6" rx="12" ry="2.2" fill="#f97316"/>
      <ellipse cx="-3" cy="-6" rx="6" ry="1.4" fill="#fde047"/>
      <g transform="translate(8, -11) rotate(22)">
        <path d="M -18 0 A 18 14 0 0 1 18 0 Z" fill="#ef4444" stroke="#111827" stroke-width="2.5" stroke-linejoin="round"/>
        <path d="M -11 -4 A 11 9 0 0 1 -2 -10" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" opacity="0.75"/>
        <rect x="-4" y="-16" width="8" height="3.2" rx="1.2" fill="#334155" stroke="#111827" stroke-width="1.6"/>
      </g>
    </g>
    '''


def coffee_mug(x: float, y: float) -> str:
    return f'''
    <g transform="translate({x}, {y})">
      <ellipse cx="2" cy="18" rx="16" ry="4.5" fill="#090d16" opacity="0.45"/>
      <path class="mug-steam-1" d="M -3 -8 C -7 -16, 1 -20, -3 -28" fill="none" stroke="#e2e8f0" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>
      <path class="mug-steam-2" d="M 4 -6 C 8 -14, 0 -19, 5 -26" fill="none" stroke="#e2e8f0" stroke-width="2" stroke-linecap="round" opacity="0.62"/>
      <path d="M 10 -2 C 19 -2, 19 12, 10 12" fill="none" stroke="#111827" stroke-width="5.2" stroke-linecap="round"/>
      <path d="M 10 -2 C 19 -2, 19 12, 10 12" fill="none" stroke="#f8fafc" stroke-width="2.4" stroke-linecap="round"/>
      <rect x="-11" y="-5" width="22" height="22" rx="4" fill="#f8fafc" stroke="#111827" stroke-width="2.4"/>
      <rect x="-11" y="3" width="22" height="6" fill="#38bdf8" opacity="0.85"/>
      <rect x="-11" y="-5" width="22" height="22" rx="4" fill="none" stroke="#111827" stroke-width="2.4"/>
      <ellipse cx="0" cy="-5" rx="10.5" ry="3.2" fill="#451a03" stroke="#111827" stroke-width="2"/>
    </g>
    '''


def sill_plant(x: float, y: float) -> str:
    return f'''
    <g transform="translate({x}, {y})">
      <ellipse cx="0" cy="0" rx="11" ry="2.8" fill="#090d16" opacity="0.35"/>
      <ellipse cx="-6" cy="-19" rx="5" ry="9" transform="rotate(-24 -6 -19)" fill="#22c55e" stroke="#111827" stroke-width="2"/>
      <ellipse cx="6" cy="-19" rx="5" ry="9" transform="rotate(24 6 -19)" fill="#22c55e" stroke="#111827" stroke-width="2"/>
      <ellipse cx="0" cy="-23" rx="5.5" ry="11" fill="#4ade80" stroke="#111827" stroke-width="2"/>
      <polygon points="-9,-12 9,-12 7,0 -7,0" fill="#c2410c" stroke="#111827" stroke-width="2.1" stroke-linejoin="round"/>
      <rect x="-11" y="-15" width="22" height="4.5" rx="1.5" fill="#ea580c" stroke="#111827" stroke-width="2"/>
    </g>
    '''


def desk_lamp(x: float, y: float, lit: bool) -> str:
    glow = '<polygon points="-6,-42 -78,42 18,42" fill="url(#lamp-cone)"/>' if lit else ''
    bulb = '#fef08a' if lit else '#cbd5e1'
    return f'''
    <g transform="translate({x}, {y})">
      {glow}
      <ellipse cx="0" cy="18" rx="15" ry="4" fill="#090d16" opacity="0.48"/>
      <path d="M 0 15 L 8 -18 L -8 -44" fill="none" stroke="#111827" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M 0 15 L 8 -18 L -8 -44" fill="none" stroke="#94a3b8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <ellipse cx="0" cy="16" rx="12" ry="4.5" fill="#334155" stroke="#111827" stroke-width="2.2"/>
      <g transform="translate(-11, -42) rotate(-32)">
        <path d="M -12 8 L -7 -7 L 7 -7 L 12 8 Z" fill="#1e293b" stroke="#111827" stroke-width="2.2" stroke-linejoin="round"/>
        <ellipse cx="0" cy="8" rx="11" ry="3.2" fill="{bulb}" stroke="#111827" stroke-width="1.8"/>
      </g>
    </g>
    '''


def shelf_plank(x: float, y: float, w: float, h: float = 11.0) -> str:
    return f'''
    <g>
      <rect x="{x}" y="{y + h}" width="{w}" height="10" fill="url(#shelf-shadow)"/>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#shelf-wood)" stroke="#111827" stroke-width="2.2"/>
      <line x1="{x + 2}" y1="{y + 2.2}" x2="{x + w - 2}" y2="{y + 2.2}" stroke="#fcd34d" stroke-opacity="0.28" stroke-width="1.3"/>
    </g>
    '''


def mini_books(x: float, y_base: float, books) -> str:
    out, cur_x = [], x
    for bw, bh, col, tilt in books:
        if tilt:
            out.append(
                f'<g transform="translate({cur_x + bw/2:.1f}, {y_base}) rotate({tilt})">'
                f'<rect x="{-bw/2:.1f}" y="{-bh}" width="{bw}" height="{bh}" rx="1.5" fill="{col}" stroke="#111827" stroke-width="2"/>'
                f'<line x1="{-bw/2 + 2.5:.1f}" y1="{-bh + 7}" x2="{bw/2 - 2.5:.1f}" y2="{-bh + 7}" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.6"/>'
                f'<line x1="{-bw/2 + 2.5:.1f}" y1="-7" x2="{bw/2 - 2.5:.1f}" y2="-7" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.6"/>'
                f'</g>'
            )
            cur_x += bw + 4
        else:
            out.append(
                f'<rect x="{cur_x:.1f}" y="{y_base - bh}" width="{bw}" height="{bh}" rx="1.5" fill="{col}" stroke="#111827" stroke-width="2"/>'
                f'<line x1="{cur_x + 2.5:.1f}" y1="{y_base - bh + 7}" x2="{cur_x + bw - 2.5:.1f}" y2="{y_base - bh + 7}" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.6"/>'
                f'<line x1="{cur_x + 2.5:.1f}" y1="{y_base - 7}" x2="{cur_x + bw - 2.5:.1f}" y2="{y_base - 7}" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.6"/>'
            )
            cur_x += bw + 1.5
    return "".join(out)


def build_manpage_svg(mode: str, stats: dict, tod: dict, sprites: dict) -> str:
    t = THEMES[mode]
    is_dusk = tod["dusk_grass"]
    sky_uri = sprites[tod["sky"]]

    wall_top = t["wall_eve0"] if is_dusk else t["wall_day0"]
    wall_bot = t["wall_eve1"] if is_dusk else t["wall_day1"]
    band_txt_hi = "#0f172a" if mode == "light" else "#f0f6fc"
    band_txt_mid = "#475569" if mode == "light" else "#cbd5e1"
    band_txt_lo = "#64748b" if mode == "light" else "#94a3b8"
    curtain_0 = "#3b234a" if is_dusk else "#1e3a5f"
    curtain_1 = "#241430" if is_dusk else "#132640"
    hill_far_0 = "#2d7a4d" if is_dusk else "#4ade80"
    hill_far_1 = "#1b4d34" if is_dusk else "#16a34a"
    hill_fg_0 = "#348a54" if is_dusk else "#86efac"
    hill_fg_1 = "#1e5938" if is_dusk else "#22c55e"

    day_names = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    wd_vals = stats["weekday_mon_sun"]
    peak_day = day_names[wd_vals.index(max(wd_vals))] if any(wd_vals) else "—"
    pub, priv = stats["pub_repos"], stats["priv_repos"]
    repo_detail = f"({pub} pub / {priv} priv · {stats['best_streak']}d streak)" if priv > 0 else f"(public · {stats['best_streak']}d streak)"

    recent_rows = []
    for idx, c in enumerate(stats["recent_commits"][:3]):
        ry = idx * 20
        recent_rows.append(
            f'<text x="0" y="{ry}" class="mono" font-size="11" fill="{t["accent"]}">{xml_esc(c["sha"])}</text>'
            f'<text x="60" y="{ry}" class="mono" font-size="11" font-weight="600" fill="{t["hi"]}">{xml_esc(shorten_repo(c["repo"]))}</text>'
            f'<text x="174" y="{ry}" class="mono" font-size="11" fill="{t["mid"]}">{xml_esc(shorten_msg(c["msg"], 29))}</text>'
        )
    recent_svg = "\n      ".join(recent_rows)

    sunbeam_el = (
        '<polygon points="852,82 700,82 586,448 796,448" fill="url(#sunbeam)" opacity="0.34"/>'
        if not tod["lamp"]
        else ""
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 642" width="900" height="642" role="img" aria-label="OFVCODE(1) — Cozy bookshelf study with Jord coding indoors by the cookout window">
  <defs>
    <clipPath id="globe-clip"><rect x="0" y="0" width="44" height="44"/></clipPath>
    <clipPath id="room-all-clip"><rect x="8" y="50" width="884" height="566"/></clipPath>
    <clipPath id="win-glass-clip"><rect x="598" y="72" width="268" height="252" rx="4"/></clipPath>

    <linearGradient id="tod-band" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{tod['c0']}"/>
      <stop offset="52%" stop-color="{tod['c1']}"/>
      <stop offset="100%" stop-color="{tod['c2']}"/>
    </linearGradient>
    <linearGradient id="tod-wash" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{tod['c0']}" stop-opacity="0.16"/>
      <stop offset="45%" stop-color="{tod['c1']}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{tod['c2']}" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="wall-g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{wall_top}"/>
      <stop offset="100%" stop-color="{wall_bot}"/>
    </linearGradient>
    <pattern id="wallpaper-stripes" width="28" height="28" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="0" y2="28" stroke="#ffffff" stroke-opacity="0.024" stroke-width="1"/>
    </pattern>

    <linearGradient id="shelf-wood" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#a8551f"/>
      <stop offset="48%" stop-color="#853d12"/>
      <stop offset="100%" stop-color="#5c280a"/>
    </linearGradient>
    <linearGradient id="shelf-stile" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#964718"/>
      <stop offset="50%" stop-color="#75340f"/>
      <stop offset="100%" stop-color="#542308"/>
    </linearGradient>
    <linearGradient id="shelf-back" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['shelf_b0']}"/>
      <stop offset="100%" stop-color="{t['shelf_b1']}"/>
    </linearGradient>
    <linearGradient id="shelf-shadow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.58"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="curtain-g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{curtain_0}"/>
      <stop offset="50%" stop-color="{curtain_1}"/>
      <stop offset="100%" stop-color="{curtain_0}"/>
    </linearGradient>
    <linearGradient id="wood-frame" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#b45309"/>
      <stop offset="100%" stop-color="#78350f"/>
    </linearGradient>
    <linearGradient id="desk-top" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#9a4613"/>
      <stop offset="35%" stop-color="#78350f"/>
      <stop offset="100%" stop-color="#451a03"/>
    </linearGradient>
    <linearGradient id="sunbeam" x1="0.8" y1="0" x2="0.2" y2="1">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.55"/>
      <stop offset="65%" stop-color="#fde047" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#fde047" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="lamp-cone" x1="0.5" y1="0" x2="0.5" y2="1">
      <stop offset="0%" stop-color="#fde047" stop-opacity="0.48"/>
      <stop offset="60%" stop-color="#f59e0b" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="hill-far-g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{hill_far_0}"/>
      <stop offset="100%" stop-color="{hill_far_1}"/>
    </linearGradient>
    <linearGradient id="hill-fg-g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{hill_fg_0}"/>
      <stop offset="65%" stop-color="{hill_fg_1}"/>
      <stop offset="100%" stop-color="#14532d"/>
    </linearGradient>
    <pattern id="grass-dots" width="7" height="7" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.2" fill="#064e3b" opacity="0.24"/>
      <circle cx="5.5" cy="5.5" r="1.0" fill="#064e3b" opacity="0.18"/>
    </pattern>

    <linearGradient id="ag-icon" x1="0.1" y1="0.95" x2="0.85" y2="0.05">
      <stop offset="0%" stop-color="#00B95C"/>
      <stop offset="36%" stop-color="#3186FF"/>
      <stop offset="68%" stop-color="#FFE432"/>
      <stop offset="100%" stop-color="#FC413D"/>
    </linearGradient>
    <radialGradient id="sh" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.5"/>
      <stop offset="65%" stop-color="#000000" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>

    <filter id="drop" x="-18%" y="-18%" width="136%" height="145%">
      <feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#000000" flood-opacity="0.5"/>
    </filter>
    <filter id="drop-sm" x="-20%" y="-20%" width="140%" height="145%">
      <feDropShadow dx="0" dy="4" stdDeviation="3.5" flood-color="#000000" flood-opacity="0.4"/>
    </filter>
  </defs>

  <style><![CDATA[
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "SF Pro Display", Inter, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: "JetBrains Mono", "SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}

    .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulseR 2.6s cubic-bezier(0.22,1,0.36,1) infinite; }}
    @keyframes pulseR {{ 0% {{ transform: scale(1); opacity: 0.65; }} 70%, 100% {{ transform: scale(2.5); opacity: 0; }} }}

    .globe-reel {{ animation: globeSpin 3.6s steps(24, end) infinite; }}
    @keyframes globeSpin {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(-1056px); }} }}

    .sky-drift {{ animation: skyPan 34s ease-in-out infinite alternate; }}
    @keyframes skyPan {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(-12px); }} }}

    .j-head {{ transform-box: fill-box; transform-origin: 50% 88%; animation: jHead 2.4s ease-in-out infinite; }}
    @keyframes jHead {{
      0%, 100% {{ transform: translate(0, 0) rotate(-1.5deg); }}
      25% {{ transform: translate(1.5px, 2.5px) rotate(1.8deg); }}
      50% {{ transform: translate(-1px, 0.4px) rotate(-2.2deg); }}
      75% {{ transform: translate(1px, 2.2px) rotate(1.2deg); }}
    }}
    .j-cap {{ transform-box: fill-box; transform-origin: 55% 75%; animation: jCap 2.4s ease-in-out -0.18s infinite; }}
    @keyframes jCap {{
      0%, 100% {{ transform: translate(0, 0) rotate(-2.2deg); }}
      25% {{ transform: translate(0.5px, 1.8px) rotate(2.4deg); }}
      50% {{ transform: translate(-0.8px, -0.6px) rotate(-2.8deg); }}
      75% {{ transform: translate(0.7px, 1.6px) rotate(1.8deg); }}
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
    @keyframes hBob {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(5.5px); }} }}

    .s1 {{ transform-box: fill-box; transform-origin: center; animation: sOne 12s cubic-bezier(0.22,1,0.36,1) infinite; }}
    .s2 {{ transform-box: fill-box; transform-origin: center; animation: sTwo 12s cubic-bezier(0.22,1,0.36,1) infinite; }}
    .s3 {{ transform-box: fill-box; transform-origin: center; animation: sThree 12s cubic-bezier(0.22,1,0.36,1) infinite; }}
    @keyframes sOne {{ 0%, 29% {{ opacity: 1; transform: scale(1); }} 33.5%, 95.5% {{ opacity: 0; transform: scale(0.95); }} 100% {{ opacity: 1; transform: scale(1); }} }}
    @keyframes sTwo {{ 0%, 29%, 67%, 100% {{ opacity: 0; transform: scale(0.95); }} 33.5%, 62.5% {{ opacity: 1; transform: scale(1); }} }}
    @keyframes sThree {{ 0%, 62.5%, 100% {{ opacity: 0; transform: scale(0.95); }} 67%, 95.5% {{ opacity: 1; transform: scale(1); }} }}

    .f1 {{ animation: fOne 12s ease-in-out infinite; }}
    .f2 {{ animation: fTwo 12s ease-in-out infinite; }}
    .f3 {{ animation: fThree 12s ease-in-out infinite; }}
    @keyframes fOne   {{ 0%, 29%, 100% {{ opacity: 1; }} 33.5%, 95.5% {{ opacity: 0; }} }}
    @keyframes fTwo   {{ 0%, 29%, 67%, 100% {{ opacity: 0; }} 33.5%, 62.5% {{ opacity: 1; }} }}
    @keyframes fThree {{ 0%, 62.5%, 100% {{ opacity: 0; }} 67%, 95.5% {{ opacity: 1; }} }}

    .pf-hop-a {{ transform-box: fill-box; transform-origin: 50% 100%; animation: hopA 2.4s cubic-bezier(0.33, 0, 0.2, 1) infinite; }}
    .pf-sh-a  {{ transform-box: fill-box; transform-origin: center; animation: shA 2.4s cubic-bezier(0.33, 0, 0.2, 1) infinite; }}
    @keyframes hopA {{
      0%, 100% {{ transform: translateY(-14px) scale(0.94, 1.07) rotate(6deg); }}
      18%      {{ transform: translateY(0px) scale(1.10, 0.90) rotate(-3deg); }}
      35%, 82% {{ transform: translateY(0px) scale(1.00, 1.00) rotate(0deg); }}
      90%      {{ transform: translateY(2px) scale(1.10, 0.90) rotate(-2deg); }}
    }}
    @keyframes shA {{ 0%, 100% {{ transform: scale(0.68); opacity: 0.25; }} 18%, 85% {{ transform: scale(1.0); opacity: 0.46; }} }}

    .pf-hop-b {{ transform-box: fill-box; transform-origin: 50% 100%; animation: hopB 2.4s cubic-bezier(0.33, 0, 0.2, 1) infinite; }}
    .pf-sh-b  {{ transform-box: fill-box; transform-origin: center; animation: shB 2.4s cubic-bezier(0.33, 0, 0.2, 1) infinite; }}
    @keyframes hopB {{
      0%, 34%, 72%, 100% {{ transform: translateY(0px) scale(1.00, 1.00) rotate(0deg); }}
      41% {{ transform: translateY(2px) scale(1.10, 0.90) rotate(2deg); }}
      50% {{ transform: translateY(-14px) scale(0.94, 1.07) rotate(-6deg); }}
      66% {{ transform: translateY(0px) scale(1.10, 0.90) rotate(2deg); }}
    }}
    @keyframes shB {{ 0%, 36%, 68%, 100% {{ transform: scale(1.0); opacity: 0.46; }} 50% {{ transform: scale(0.68); opacity: 0.25; }} }}

    .far-patrol-1 {{ animation: farWalk1 9s ease-in-out infinite alternate; }}
    @keyframes farWalk1 {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(36px); }} }}
    .far-patrol-2 {{ animation: farWalk2 11s ease-in-out infinite alternate; }}
    @keyframes farWalk2 {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-28px); }} }}

    .pf-hop-far {{ transform-box: fill-box; transform-origin: 50% 100%; animation: hopFar 1.1s ease-in-out infinite; }}
    .pf-sh-far  {{ transform-box: fill-box; transform-origin: center; animation: shFar 1.1s ease-in-out infinite; }}
    @keyframes hopFar {{ 0%, 100% {{ transform: translateY(0px) scale(1.06, 0.94); }} 50% {{ transform: translateY(-8px) scale(0.95, 1.06); }} }}
    @keyframes shFar  {{ 0%, 100% {{ transform: scale(1.0); opacity: 0.42; }} 50% {{ transform: scale(0.72); opacity: 0.22; }} }}

    .ball-x {{ animation: ballX 2.4s linear infinite; }}
    @keyframes ballX {{ 0% {{ transform: translateX(0px); }} 50% {{ transform: translateX(52px); }} 100% {{ transform: translateX(0px); }} }}
    .ball-y {{ animation: ballY 1.2s cubic-bezier(0.33, 0, 0.67, 1) infinite; }}
    @keyframes ballY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-42px); }} }}
    .ball-spin {{ transform-box: fill-box; transform-origin: center; animation: bSpin 1.6s linear infinite; }}
    @keyframes bSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}

    .smoke-1 {{ animation: smk 3.2s ease-out infinite; }}
    .smoke-2 {{ animation: smk 3.2s ease-out -1.6s infinite; }}
    @keyframes smk {{
      0% {{ transform: translateY(6px) scale(0.6); opacity: 0; }}
      25% {{ opacity: 0.72; }}
      100% {{ transform: translateY(-26px) scale(1.25); opacity: 0; }}
    }}
    .mug-steam-1 {{ animation: mStm 2.6s ease-out infinite; }}
    .mug-steam-2 {{ animation: mStm 2.6s ease-out -1.3s infinite; }}
    @keyframes mStm {{
      0% {{ transform: translateY(4px); opacity: 0; }}
      35% {{ opacity: 0.68; }}
      100% {{ transform: translateY(-14px); opacity: 0; }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      .pulse, .globe-reel, .sky-drift, .j-head, .j-cap, .j-eyes, .e-open, .e-shut, .h-l, .h-r,
      .pf-hop-a, .pf-hop-b, .pf-hop-far, .ball-x, .ball-y, .ball-spin, .smoke-1, .smoke-2,
      .mug-steam-1, .mug-steam-2 {{ animation: none; }}
    }}
  ]]></style>

  <!-- UNIFIED COZY STUDY ROOM -->
  <g clip-path="url(#room-all-clip)">
    <rect x="8" y="50" width="884" height="566" fill="url(#wall-g)"/>
    <rect x="8" y="50" width="884" height="566" fill="url(#wallpaper-stripes)"/>

    <!-- LEFT: OAK BOOKSHELF -->
    <g>
      <rect x="20" y="64" width="540" height="542" rx="4" fill="#000000" opacity="0.35"/>
      <rect x="16" y="60" width="538" height="544" fill="url(#shelf-back)" stroke="#111827" stroke-width="2.6"/>
      <rect x="16" y="60" width="12" height="544" fill="url(#shelf-stile)" stroke="#111827" stroke-width="2.2"/>
      <rect x="542" y="60" width="12" height="544" fill="url(#shelf-stile)" stroke="#111827" stroke-width="2.2"/>

      {shelf_plank(12, 58, 546, 12)}

      <!-- SHELF 1: IDENTITY -->
      <g transform="translate(42, 92)">
        <text x="0" y="0" class="mono" font-size="10" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">NAME</text>
        <text x="0" y="34" class="sans" font-size="36" font-weight="780" letter-spacing="-1.6" fill="{t['hi']}">hash</text>
        <text x="92" y="32" class="mono" font-size="13.5" fill="{t['mid']}">— professional vibecoder</text>
        <text x="0" y="58" class="sans" font-size="14" fill="{t['mid']}">CS student building web apps, Linux tooling, and AI agents.</text>
        <text x="0" y="80" class="mono" font-size="11.5" fill="{t['lo']}">HARNESS=<tspan fill="{t['hi']}" font-weight="600">hermes</tspan></text>
      </g>
      {mini_books(472, 192, [(13, 44, "#2563eb", 0), (12, 38, "#ea580c", 0), (14, 48, "#16a34a", 0), (11, 36, "#9333ea", -12)])}
      {shelf_plank(28, 192, 514, 11)}

      <!-- SHELF 2: AI TOOLS -->
      <g transform="translate(42, 224)">
        <text x="0" y="0" class="mono" font-size="10" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">AI TOOLS</text>
        <g transform="translate(0, 28)">
          <text x="0" y="0" class="mono" font-size="11" fill="{t['dim']}">01</text>
          <g transform="translate(24, -12.5) scale(0.70)"><path d="{CLAUDE_ICON}" fill="#D97757" fill-rule="nonzero"/></g>
          <text x="48" y="0" class="sans" font-size="15" font-weight="700" fill="{t['hi']}">Claude</text>
          <text x="150" y="0" class="mono" font-size="11.5" fill="{t['lo']}">anthropic</text>
          <text x="236" y="0" class="mono" font-size="11.5" fill="{t['mid']}">reasoning &amp; shipping</text>
          <circle class="f1" cx="478" cy="-4" r="3.5" fill="#D97757"/>
        </g>
        <line x1="0" y1="41" x2="486" y2="41" stroke="rgba(255,255,255,0.09)" stroke-width="1" stroke-dasharray="2 3"/>
        <g transform="translate(0, 62)">
          <text x="0" y="0" class="mono" font-size="11" fill="{t['dim']}">02</text>
          <g transform="translate(24, -12.5) scale(0.70)"><path d="{OPENAI_ICON}" fill="{t['openai']}" fill-rule="evenodd"/></g>
          <text x="48" y="0" class="sans" font-size="15" font-weight="700" fill="{t['hi']}">Codex</text>
          <text x="150" y="0" class="mono" font-size="11.5" fill="{t['lo']}">openai</text>
          <text x="236" y="0" class="mono" font-size="11.5" fill="{t['mid']}">terminal &amp; refactors</text>
          <circle class="f2" cx="478" cy="-4" r="3.5" fill="#10A37F"/>
        </g>
        <line x1="0" y1="75" x2="486" y2="75" stroke="rgba(255,255,255,0.09)" stroke-width="1" stroke-dasharray="2 3"/>
        <g transform="translate(0, 96)">
          <text x="0" y="0" class="mono" font-size="11" fill="{t['dim']}">03</text>
          <g transform="translate(24, -12.5) scale(0.70)"><path d="{AG_ICON}" fill="url(#ag-icon)"/></g>
          <text x="48" y="0" class="sans" font-size="15" font-weight="700" fill="{t['hi']}">Antigravity</text>
          <text x="150" y="0" class="mono" font-size="11.5" fill="{t['lo']}">google</text>
          <text x="236" y="0" class="mono" font-size="11.5" fill="{t['mid']}">autonomous agents</text>
          <circle class="f3" cx="478" cy="-4" r="3.5" fill="#3186FF"/>
        </g>
      </g>
      {shelf_plank(28, 338, 514, 11)}

      <!-- SHELF 3: TELEMETRY -->
      <g transform="translate(42, 372)">
        <text x="0" y="0" class="mono" font-size="10" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">TELEMETRY</text>
        <text x="0" y="24" class="mono" font-size="12.5" fill="{t['mid']}">commits <tspan fill="{t['hi']}" font-weight="700">{stats['all_time_commits']}</tspan> <tspan fill="{t['lo']}">({stats['commits']} in {stats['year']}, +{stats['last7']} last 7d)</tspan></text>
        <text x="0" y="45" class="mono" font-size="12.5" fill="{t['mid']}">repos   <tspan fill="{t['hi']}" font-weight="700">{stats['total_repos']}</tspan> <tspan fill="{t['lo']}">{xml_esc(repo_detail)}</tspan></text>
        {lang_bar_svg(stats['top_langs'], 0, 58, 444, 3.5)}
        {lang_legend_svg(stats['top_langs'], 0, 77, t)}
      </g>
      {mini_books(500, 464, [(14, 34, "#dc2626", 0), (12, 42, "#0284c7", 0)])}
      {shelf_plank(28, 464, 514, 11)}

      <!-- SHELF 4: RECENT COMMITS -->
      <g transform="translate(42, 498)">
        <text x="0" y="0" class="mono" font-size="10" font-weight="700" letter-spacing="1.6" fill="{t['lo']}">RECENT</text>
        <g transform="translate(0, 24)">
          {recent_svg}
        </g>
      </g>
      {mini_books(512, 592, [(13, 30, "#f59e0b", 0)])}
      {shelf_plank(12, 592, 546, 12)}
    </g>

    <!-- RIGHT: WINDOW LOOKING OUT AT COOKOUT + JORD AT DESK -->
    <g>
      <g clip-path="url(#win-glass-clip)">
        <image class="sky-drift" href="{sky_uri}" x="556" y="64" width="330" height="236" preserveAspectRatio="xMaxYMin slice"/>

        <path d="M 580 246 Q 665 224 750 238 T 890 228 L 890 340 L 580 340 Z" fill="url(#hill-far-g)"/>
        <path d="M 580 246 Q 665 224 750 238 T 890 228 L 890 340 L 580 340 Z" fill="url(#grass-dots)"/>
        <path d="M 580 246 Q 665 224 750 238 T 890 228" fill="none" stroke="#111827" stroke-width="2.2"/>

        {kettle_grill(644, 232, 0.68)}
        <g transform="translate(686, 256)">
          <g class="far-patrol-1">
            {puffle_on_grass(sprites['p_purple'], 21, look_x=1.0, hop_cls='pf-hop-far', sh_cls='pf-sh-far')}
          </g>
        </g>
        <g transform="translate(838, 254)">
          <g class="far-patrol-2">
            {puffle_on_grass(sprites['p_green'], 22, look_x=-1.0, hop_cls='pf-hop-far', sh_cls='pf-sh-far')}
          </g>
        </g>

        <path d="M 580 278 Q 690 264 785 276 T 890 270 L 890 340 L 580 340 Z" fill="url(#hill-fg-g)"/>
        <path d="M 580 278 Q 690 264 785 276 T 890 270 L 890 340 L 580 340 Z" fill="url(#grass-dots)"/>
        <path d="M 580 278 Q 690 264 785 276 T 890 270" fill="none" stroke="#111827" stroke-width="2.4"/>

        <g transform="translate(638, 308)">
          {puffle_on_grass(sprites['p_blue'], 26, look_x=1.3, hop_cls='pf-hop-a', sh_cls='pf-sh-a')}
        </g>
        <g transform="translate(694, 300)">
          {puffle_on_grass(sprites['p_orange'], 26, look_x=-1.3, hop_cls='pf-hop-b', sh_cls='pf-sh-b')}
        </g>
        <g transform="translate(640, 268)">
          <g class="ball-x">
            <g class="ball-y">
              <g class="ball-spin">
                <circle cx="0" cy="0" r="7.5" fill="#ffffff" stroke="#111827" stroke-width="1.8"/>
                <path d="M 0 -7.5 A 7.5 7.5 0 0 1 6.7 3.3 L 0 0 Z" fill="#ef4444"/>
                <path d="M -6.7 3.3 A 7.5 7.5 0 0 1 0 -7.5 L 0 0 Z" fill="#38bdf8"/>
                <path d="M 6.7 3.3 A 7.5 7.5 0 0 1 -6.7 3.3 L 0 0 Z" fill="#facc15"/>
                <circle cx="0" cy="0" r="2.0" fill="#ffffff" stroke="#111827" stroke-width="1.1"/>
                <circle cx="0" cy="0" r="7.5" fill="none" stroke="#111827" stroke-width="1.8"/>
              </g>
            </g>
          </g>
        </g>

        <polygon points="614,72 644,72 598,176 598,136" fill="#ffffff" opacity="0.14"/>
        <polygon points="656,72 668,72 598,214 598,196" fill="#ffffff" opacity="0.10"/>

        <rect x="729" y="72" width="7" height="252" fill="url(#wood-frame)" stroke="#111827" stroke-width="2"/>
        <rect x="598" y="182" width="268" height="7" fill="url(#wood-frame)" stroke="#111827" stroke-width="2"/>
      </g>

      <rect x="595" y="69" width="274" height="258" rx="4" fill="none" stroke="#111827" stroke-width="9"/>
      <rect x="595" y="69" width="274" height="258" rx="4" fill="none" stroke="url(#wood-frame)" stroke-width="4.5"/>
      <rect x="586" y="324" width="292" height="15" rx="3" fill="url(#wood-frame)" stroke="#111827" stroke-width="2.6"/>
      <line x1="590" y1="328" x2="874" y2="328" stroke="#fcd34d" stroke-opacity="0.28" stroke-width="1.4"/>

      <rect x="578" y="59" width="308" height="6" rx="3" fill="#334155" stroke="#111827" stroke-width="2"/>
      <circle cx="580" cy="62" r="5" fill="#475569" stroke="#111827" stroke-width="2"/>
      <circle cx="884" cy="62" r="5" fill="#475569" stroke="#111827" stroke-width="2"/>
      <path d="M 580 65 L 614 65 Q 608 180 598 242 Q 608 292 606 336 L 580 336 Z" fill="url(#curtain-g)" stroke="#111827" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M 884 65 L 850 65 Q 856 180 866 242 Q 856 292 858 336 L 884 336 Z" fill="url(#curtain-g)" stroke="#111827" stroke-width="2.4" stroke-linejoin="round"/>

      {sill_plant(622, 325)}
      {sunbeam_el}

      <rect x="572" y="388" width="320" height="76" fill="url(#desk-top)"/>
      <line x1="572" y1="388" x2="892" y2="388" stroke="#111827" stroke-width="3"/>
      <line x1="572" y1="391" x2="892" y2="391" stroke="#f59e0b" stroke-opacity="0.22" stroke-width="1.5"/>
      <path d="M 592 414 Q 645 411 690 415 M 780 444 Q 830 440 875 444 M 605 448 Q 660 445 710 449" fill="none" stroke="#3b1604" stroke-width="1.6" stroke-linecap="round" opacity="0.5"/>

      {coffee_mug(614, 412)}
      {desk_lamp(864, 404, lit=tod['lamp'])}

      <!-- JORD AT DESK -->
      <g transform="translate(744, 368) scale(0.86)">
        <ellipse cx="0" cy="78" rx="82" ry="13" fill="url(#sh)"/>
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
        <g class="h-l"><image href="{sprites['fingers']}" x="-97" y="4" width="43" height="37" preserveAspectRatio="xMidYMid meet"/></g>
        <g class="h-r"><g transform="translate(72, 4) scale(-1, 1)"><image href="{sprites['fingers']}" x="0" y="0" width="43" height="37" preserveAspectRatio="xMidYMid meet"/></g></g>
        <g filter="url(#drop)">
          <g class="s1"><image href="{sprites['claude']}" x="-82" y="-42" width="164" height="131" preserveAspectRatio="xMidYMid meet"/></g>
          <g class="s2"><image href="{sprites['openai']}" x="-82" y="-62" width="164" height="158" preserveAspectRatio="xMidYMid meet"/></g>
          <g class="s3"><image href="{sprites['antigravity']}" x="-82" y="-62" width="164" height="158" preserveAspectRatio="xMidYMid meet"/></g>
        </g>
      </g>

      <!-- UNDER-DESK CUBBY SHELF -->
      <rect x="572" y="464" width="320" height="140" fill="url(#shelf-back)" stroke="#111827" stroke-width="2.4"/>
      {shelf_plank(572, 464, 320, 10)}
      {shelf_plank(572, 592, 320, 12)}
      <rect x="881" y="464" width="11" height="140" fill="url(#shelf-stile)" stroke="#111827" stroke-width="2.2"/>
      <rect x="572" y="464" width="10" height="140" fill="url(#shelf-stile)" stroke="#111827" stroke-width="2.2"/>

      <g transform="translate(596, 484)">
        <text x="0" y="10" class="mono" font-size="10" letter-spacing="1.4" fill="{t['lo']}">COMMITS · 26W</text>
        <text x="272" y="10" text-anchor="end" class="mono" font-size="10" fill="{t['accent']}">+{stats['last7']} this wk</text>
        {weekly_bars_svg(stats['weekly_26'], 0, 15, 272, 24, t)}
        <line x1="0" y1="44" x2="272" y2="44" stroke="rgba(255,255,255,0.10)" stroke-width="1"/>
      </g>

      <g transform="translate(596, 537)">
        <text x="0" y="10" class="mono" font-size="10" letter-spacing="1.4" fill="{t['lo']}">CADENCE · MON–SUN</text>
        <text x="272" y="10" text-anchor="end" class="mono" font-size="10" fill="{t['lo']}">peak {peak_day}</text>
        {weekday_bars_svg(stats['weekday_mon_sun'], 0, 15, 272, 22, t)}
      </g>
    </g>
  </g>

  <!-- LIVE TIME-OF-DAY HORIZON BAND + 3D GLOBE -->
  <rect x="8" y="2" width="884" height="48" fill="url(#tod-wash)"/>
  <rect x="8" y="0" width="884" height="2" fill="url(#tod-band)"/>
  <line x1="8" y1="50" x2="892" y2="50" stroke="{t['rule']}" stroke-width="1"/>

  <g transform="translate(14, 4)" filter="url(#drop-sm)">
    <g clip-path="url(#globe-clip)">
      <image class="globe-reel" href="{sprites['globe']}" x="0" y="0" width="1056" height="44" preserveAspectRatio="none"/>
    </g>
  </g>

  <g transform="translate(68, 22)">
    <g transform="translate(0, -10.5) scale(0.95)">{tod['icon']}</g>
    <text x="19" y="0" class="mono" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{tod['accent']}">{tod['label']}</text>
    <text x="132" y="0" class="mono" font-size="11" fill="{band_txt_hi}">{tod['clock']}</text>
    <text x="208" y="0" class="mono" font-size="11" fill="{band_txt_mid}">·  {tod['note']}</text>
    <text x="0" y="16" class="mono" font-size="9.5" letter-spacing="0.9" fill="{band_txt_lo}">DAY / NIGHT · AMERICA/NEW_YORK</text>
  </g>

  <text x="515" y="29" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="1.8" fill="{band_txt_lo}">GENERAL COMMANDS MANUAL</text>
  <circle class="pulse" cx="802" cy="25" r="3.2" fill="{tod['accent']}"/>
  <circle cx="802" cy="25" r="2.8" fill="{tod['accent']}"/>
  <text x="890" y="29" text-anchor="end" class="mono" font-size="11.5" font-weight="700" letter-spacing="1" fill="{band_txt_hi}">OFVCODE(1)</text>

  <!-- Footer -->
  <line x1="8" y1="616" x2="892" y2="616" stroke="{t['rule']}" stroke-width="1"/>
  <text x="8" y="634" class="mono" font-size="10.5" fill="{band_txt_lo}">linux · web · agents</text>
  <text x="450" y="634" text-anchor="middle" class="mono" font-size="10.5" fill="{band_txt_lo}">UPDATED {tod['stamp'].upper()}</text>
  <text x="892" y="634" text-anchor="end" class="mono" font-size="10.5" fill="{band_txt_lo}">hash — @ofvcode</text>
</svg>
'''


def build_link_svg(mode: str, label: str, width: int, with_discord: bool = False) -> str:
    t = THEMES[mode]
    tx = 24 if with_discord else 2
    ax = width - 16
    icon = f'<g transform="translate(2, 4.5) scale(0.68)"><path d="{DISCORD_ICON}" fill="#5865F2"/></g>' if with_discord else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 26" width="{width}" height="26" role="img" aria-label="{xml_esc(label)}">
  <style><![CDATA[.mono {{ font-family: "JetBrains Mono", "SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}]]></style>
  {icon}
  <text x="{tx}" y="17" class="mono" font-size="12.5" font-weight="600" fill="{t['link_hi']}">{xml_esc(label)}</text>
  <path d="M {ax} 16 L {ax+6.5} 9.5 M {ax+1.5} 9.5 L {ax+6.5} 9.5 L {ax+6.5} 14.5" fill="none" stroke="{t['link_lo']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="2" y1="24" x2="{width - 6}" y2="24" stroke="{t['link_rule']}" stroke-width="1"/>
</svg>
'''


def main():
    token = os.environ.get("GH_STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token and os.path.exists("/home/ubuntu/.hermes/secrets/github-ofvcode.env"):
        token = open("/home/ubuntu/.hermes/secrets/github-ofvcode.env").read().strip().split("=", 1)[1]

    stats = fetch_live_stats(token)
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
        "sky_sun": load_b64("sky-sun.jpg", "image/jpeg"),
        "sky_dusk": load_b64("sky-dusk.jpg", "image/jpeg"),
        "sky_night": load_b64("sky-night.jpg", "image/jpeg"),
        "p_blue": load_b64("puffle-blue.png"),
        "p_orange": load_b64("puffle-orange.png"),
        "p_purple": load_b64("puffle-purple.png"),
        "p_green": load_b64("puffle-green.png"),
    }

    for mode in ("dark", "light"):
        svg = build_manpage_svg(mode, stats, tod, sprites)
        ET.fromstring(svg)
        out_path = os.path.join(ASSETS_DIR, f"manpage-{mode}.svg")
        with open(out_path, "w") as f:
            f.write(svg)
        print(f"OK {os.path.basename(out_path)} ({os.path.getsize(out_path)//1024} KB) [{tod['label']} {tod['clock']}]")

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
