"""Generate profile SVGs from unauthenticated GitHub public REST data."""

import argparse
import json
import re
import sys
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

if __name__ == "__main__":
    from brandkit import cards
    from brandkit.isparta import build as isparta
else:
    from scripts.brandkit import cards
    from scripts.brandkit.isparta import build as isparta

OWNER = "yancongya"
PROJECTS = ("iSparta-next", "wechat-mcp-macos", "mac-dev-cleanup", "skilldo",
            "bitwardenagents", "QuickLook.Plugin.PluginManager", "swarm-builder", "duik-zh")
EVENT_LABELS = {
    "PushEvent": "Push", "PullRequestEvent": "PR", "IssuesEvent": "Issue",
    "IssueCommentEvent": "Comment", "PullRequestReviewEvent": "Review",
    "PullRequestReviewCommentEvent": "Review", "CreateEvent": "Create ref",
    "DeleteEvent": "Delete", "ReleaseEvent": "Release", "ForkEvent": "Fork", "WatchEvent": "Star",
}
REPO_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")


def get(path, allow_missing=False):
    req = Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "yancongya-public-profile",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urlopen(req, timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        if allow_missing and error.code == 404:
            return None
        raise


def natural(value):
    return value if type(value) is int and value >= 0 else None


def utc_date(value):
    if not isinstance(value, str):
        return None
    try:
        when = datetime.fromisoformat(value)
        return when.astimezone(UTC).date() if when.tzinfo else None
    except (ValueError, OverflowError):
        return None


def project(name, repo):
    if (not isinstance(repo, dict) or repo.get("private") is not False
            or repo.get("visibility") != "public"
            or str(repo.get("full_name", "")).casefold() != f"{OWNER}/{name}".casefold()):
        return name, None, None
    return name, natural(repo.get("stargazers_count")), utc_date(repo.get("pushed_at"))


def events(retrieve=get):
    result = []
    for page in range(1, 4):
        batch = retrieve(f"/users/{OWNER}/events/public?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError("unexpected public event response")
        result.extend(batch)
        if len(batch) < 100:
            return result, len(result) < 300
    return result, False


def histogram(rows, exhaustive, today):
    counts, dates, recent, seen = Counter(), [], [], set()
    for row in rows:
        if not isinstance(row, dict) or row.get("public") is not True:
            continue
        day = utc_date(row.get("created_at"))
        repo = row.get("repo")
        name = repo.get("name", "") if isinstance(repo, dict) else ""
        if day is None or not isinstance(name, str) or not REPO_NAME.fullmatch(name):
            exhaustive = False
            continue
        if isinstance(row.get("id"), str):
            if row["id"] in seen:
                continue
            seen.add(row["id"])
        counts[day] += 1
        dates.append(day)
        kind = row.get("type")
        label = EVENT_LABELS.get(kind, "Other") if isinstance(kind, str) else "Other"
        payload = row.get("payload")
        if kind == "CreateEvent" and isinstance(payload, dict):
            ref_type = payload.get("ref_type")
            if isinstance(ref_type, str):
                label = {"repository": "Create repo", "branch": "Create branch", "tag": "Create tag"}.get(ref_type, label)
        recent.append((day, label, name))
    oldest = min(dates, default=None)
    # The endpoint only retains a bounded timeline. Even with all pages, the UTC
    # boundary day can be clipped and today can be delayed. Show closed days only.
    days = [today - timedelta(days=i) for i in range(29, 0, -1)]
    daily = [(day, counts[day] if exhaustive or (oldest is not None and day > oldest)
              else None) for day in days]
    return daily, sorted(recent, key=lambda item: item[0], reverse=True)[:5]


def text(x, y, value, css=""):
    return f'<text x="{x}" y="{y}" class="{css}">{escape(str(value))}</text>'


def svg(label, height, body, width=740):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<style>
.panel{{fill:#0d1117;stroke:#30363d}} text{{fill:#e6edf3;font:16px system-ui,sans-serif}} .heading{{font-size:21px;font-weight:700}} .muted{{fill:#9ba7b4;font-size:13px}} .accent{{fill:#79c0ff}} .none{{fill:#21262d}} .unknown{{fill:none;stroke:#8b949e;stroke-dasharray:2 2}} .l1{{fill:#0e4429}} .l2{{fill:#006d32}} .l3{{fill:#26a641}} .l4{{fill:#39d353}}
@media (prefers-color-scheme:light){{ .panel{{fill:#f6f8fa;stroke:#d0d7de}} text{{fill:#1f2328}} .muted{{fill:#4b596b}} .accent{{fill:#0756a4}} .none{{fill:#e8edf2}} .unknown{{stroke:#6e7781}} .l1{{fill:#9be9a8}} .l2{{fill:#40c463}} .l3{{fill:#30a14e}} .l4{{fill:#216e39}} }}
</style>
<rect class="panel" x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="{min(height // 4, 12)}"/>
{''.join(body)}
</svg>
'''


# Title, purpose, accent, icon
REPO_CARDS = {
    "iSparta-next": ("iSparta", "Batch convert and compress animated images", "#c6ef50", "M6 4h6l6 8-6 8H6l6-8Z"),
    "QuickLook.Plugin.PluginManager": ("QuickLook Plugin Manager", "Manage Windows previews for PAG, SVGA & video", "#a6d5af", "M3 4h7v7H3z M3 14h7v7H3z M13 14h7v7h-7z M15 2l7 2-2 7-7-2z"),
    "skilldo": ("SkillDo", "Sync AI Agent Skills across coding tools", "#79f0ca", "M4 14V7Q4 3 8 3h6 M11 8h6q4 0 4 4v5q0 4-4 4h-6q-4 0-4-4v-5q0-4 4-4z"),
    "wechat-mcp-macos": ("WeChat MCP", "Search and summarize WeChat chats on macOS", "#77dca2", "M19 10c0-5-4-7-8-7s-9 3-9 7q0 3 3 5l-1 4 5-2 M22 15a6 5 0 1 0-3 4l2 2-1-3q2-1 2-3 M7 9h.2 M12 9h.2"),
    "mac-dev-cleanup": ("mac-dev-cleanup", "Clear development caches on macOS", "#ffc47e", "M5 13l6-6 6 6-6 7H4l-2-3z M14 10l7-7 M6 20l3-4 M18 17v5 M15.5 19.5h5"),
    "bitwardenagents": ("Bitwarden Agents", "Manage Bitwarden vaults with AI agents", "#8ec5ff", "M12 2l9 3v6q0 7-9 11Q3 18 3 11V5z M12 14v2 M14 11a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z"),
    "swarm-builder": ("swarm-builder", "Rebuild web pages with a swarm of cursors", "#c5acff", "M3 3l6 17 3-7 8-3z M17 2v3 M21 15l-3-1 M13 17l5 5"),
    "duik-zh": ("Duik Docs", "Chinese guide to rigging in After Effects", "#ffd479", "M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15"),
}


def repo_card(name, info):
    title, description, color, icon = REPO_CARDS[name]
    label = escape(f"{title} · {description} · {info}")
    stars, pushed = info.split("　·　")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="392" height="126" viewBox="0 0 392 126" role="img" aria-label="{label}">
<title>{label}</title>
<style>
text{{font-family:system-ui,"Microsoft YaHei UI","PingFang SC",sans-serif;fill:#1c2923}}
.card{{fill:#f8faf7;stroke:#d1dbd4}}.desc{{fill:#394941}}.meta{{fill:#56665e}}
@media(prefers-color-scheme:dark){{
.card{{fill:#151b23;stroke:#303a46}}text{{fill:#f0f4f8}}.desc{{fill:#cbd4de}}.meta{{fill:#a0acba}}
}}
</style>
<rect class="card" x=".5" y=".5" width="391" height="125" rx="14"/>
<g transform="translate(17 17)" stroke-linejoin="round" stroke-linecap="round">
<rect width="36" height="36" rx="10" fill="{color}"/>
<path d="{icon}" transform="translate(6 6)" stroke="#15211d" stroke-width="1.85" fill="{'#15211d' if name=='iSparta-next' else 'none'}"/>
</g>
<text x="65" y="42" font-size="19" font-weight="700">{escape(title)}</text>
<path d="M361 36l11-11m-11 0h11v11" stroke="#84928e" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
<text class="desc" x="18" y="77" font-size="14">{escape(description)}</text>
<g class="meta" font-size="13"><text class="meta" x="18" y="107">{escape(stars)}</text><text class="meta" x="90" y="107" id="release"></text>
<text class="meta" x="374" y="107" text-anchor="end">{escape(pushed)}</text></g>
</svg>
"""


def event_kind(label):
    if label == "Star":
        return "star"
    if label == "Fork":
        return "fork"
    if label.startswith("Create"):
        return "create"
    if label == "Push":
        return "push"
    return "other"


def event_icon(x, y, label):
    kind = event_kind(label)
    if kind == "star":
        shape = '<path class="k-star" d="m8 0 2.3 4.9 5.4.7-4 3.8 1 5.4L8 12.2 3.3 14.8l1-5.4-4-3.8 5.4-.7Z"/>'
    elif kind == "fork":
        shape = ('<g fill="none" class="k-fork" stroke-width="1.7">'
                 '<path d="M4 5v1a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V5M8 8v3"/>'
                 '<circle cx="4" cy="3" r="2"/><circle cx="12" cy="3" r="2"/>'
                 '<circle cx="8" cy="13" r="2"/></g>')
    elif kind == "create":
        shape = '<path class="k-create" d="M8 0q1.3 6.7 8 8-6.7 1.3-8 8Q6.7 9.3 0 8 6.7 6.7 8 0Z"/>'
    elif kind == "push":
        shape = ('<g fill="none" class="k-push" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
                 '<path d="M8 10.2V2.6M4.9 5.7 8 2.6l3.1 3.1"/>'
                 '<path d="M3.2 10.2v2.4a1.3 1.3 0 0 0 1.3 1.3h7a1.3 1.3 0 0 0 1.3-1.3v-2.4"/></g>')
    else:
        shape = '<circle class="k-other" cx="8" cy="8" r="3"/>'
    return f'<g transform="translate({x} {y})" aria-hidden="true">{shape}</g>'


def activity_card(recent, *, compact=False, still=False):
    width, pad = (496, 18) if compact else (832, 24)
    art = "report-scout-still.svg" if still else "report-scout.svg"
    source = (Path(__file__).resolve().parents[1] / "assets" / art).read_text(encoding="utf-8")
    illustration = source.split(">", 1)[1].rsplit("</svg>", 1)[0]
    illustration = re.sub(r"<title\\b[^>]*>[^<]*</title>", "", illustration, count=1)
    if compact:
        row_top, row_h, chip, chip_pad, icon_pad = 54, 34, 24, 5, 4
        title_y, meta_y = 34, 32
        kind_x, repo_x = pad + 34, pad + 132
        wm_x, wm_y, wm_scale = 406, 132, .36
    else:
        row_top, row_h, chip, chip_pad, icon_pad = 62, 38, 28, 5, 6
        title_y, meta_y = 40, 38
        kind_x, repo_x = pad + 38, pad + 146
        wm_x, wm_y, wm_scale = 666, 128, .6
    rows = max(1, len(recent))
    height = row_top + rows * row_h + (12 if compact else 14)
    date_right = width - pad
    wm_size = 280 * wm_scale
    clip_right = date_right - (42 if compact else 46)
    heading_style = ' style="font-size:19px"' if compact else ''
    meta_size = ' style="font-size:11.5px"' if compact else ''
    repo_class = "repo" if not compact else "repo compact"

    parts = [
        '<style>'
        '.panel{fill:#fbfaf5;stroke:#d8e0d2}'
        'text{fill:#193025;stroke:none;paint-order:normal;font-family:system-ui,"Microsoft YaHei UI","PingFang SC","Noto Sans CJK SC",sans-serif}'
        '.heading{font-size:21px;font-weight:750;letter-spacing:.2px}'
        '.meta{fill:#5f7769;font-size:12px;font-weight:550}'
        '.muted{fill:#5f7769;font-size:12px}'
        '.row-line{stroke:#dfe6d7}'
        '.repo{fill:#193025;font-size:15px;font-weight:600}'
        '.repo.compact{font-size:14px}'
        '.kind{font-size:12.5px;font-weight:650}'
        '.k-star{fill:#b7791f}.chip-star{fill:#b7791f;fill-opacity:.13}'
        '.k-fork{stroke:#1b63c9}.chip-fork{fill:#1b63c9;fill-opacity:.11}'
        '.k-create{fill:#7443c4}.chip-create{fill:#7443c4;fill-opacity:.12}'
        '.k-push{stroke:#177a36}.chip-push{fill:#177a36;fill-opacity:.12}'
        '.k-other{fill:#63776b}.chip-other{fill:#63776b;fill-opacity:.12}'
        '.t-star{fill:#94600f}.t-fork{fill:#1a5cbb}.t-create{fill:#6937bd}.t-push{fill:#136b2e}.t-other{fill:#5b6f63}'
        '.mascot{opacity:.22}.mascot.compact{opacity:.17}'
        '@media(prefers-color-scheme:dark){'
        '.panel{fill:#111914;stroke:#2c3d34}'
        'text{fill:#edf5e9}'
        '.meta,.muted{fill:#93ad9f}'
        '.row-line{stroke:#24332c}'
        '.repo{fill:#e9f2e6}'
        '.k-star{fill:#f0b232}.chip-star{fill:#f0b232;fill-opacity:.16}'
        '.k-fork{stroke:#7cc4f5}.chip-fork{fill:#7cc4f5;fill-opacity:.15}'
        '.k-create{fill:#c9a6ff}.chip-create{fill:#c9a6ff;fill-opacity:.15}'
        '.k-push{stroke:#5cc97d}.chip-push{fill:#5cc97d;fill-opacity:.15}'
        '.k-other{fill:#8fa69a}.chip-other{fill:#8fa69a;fill-opacity:.14}'
        '.t-star{fill:#f0b232}.t-fork{fill:#8ccbf7}.t-create{fill:#cfb0ff}.t-push{fill:#6fd18d}.t-other{fill:#9db3a6}'
        '.mascot{opacity:.23}.mascot.compact{opacity:.20}'
        '}'
        '</style>',
        f'<defs>'
        f'<clipPath id="act-card"><rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12"/></clipPath>'
        f'<radialGradient id="act-glow" cx="1" cy="1" r="1">'
        f'<stop offset="0" stop-color="#cfe95a" stop-opacity=".20"/><stop offset="1" stop-color="#cfe95a" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="act-fade" x1="{wm_x}" y1="{wm_y}" x2="{wm_x + wm_size:g}" y2="{wm_y + wm_size:g}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".38" stop-color="#4a4a4a"/><stop offset="1" stop-color="#fff"/>'
        f'</linearGradient>'
        f'<mask id="act-mask" maskUnits="userSpaceOnUse" x="{wm_x}" y="{wm_y}" width="{wm_size:g}" height="{wm_size:g}">'
        f'<rect x="{wm_x}" y="{wm_y}" width="{wm_size:g}" height="{wm_size:g}" fill="url(#act-fade)"/>'
        f'</mask>'
        f'<clipPath id="repo-label"><rect x="{repo_x}" y="{row_top}" width="{clip_right - repo_x}" height="{rows * row_h}"/></clipPath>'
        f'</defs>',
        f'<rect class="panel" x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12"/>',
        f'<g clip-path="url(#act-card)">'
        f'<circle cx="{width}" cy="{height}" r="{int(wm_size * 1.15)}" fill="url(#act-glow)"/>'
        f'<g class="mascot{" compact" if compact else ""}" mask="url(#act-mask)"><g transform="translate({wm_x} {wm_y}) scale({wm_scale})">{illustration}</g></g>'
        f'</g>',
        text(pad, title_y, "Activity", "heading").replace('class="heading"', f'class="heading"{heading_style}'),
    ]
    if recent:
        meta = f"{len(recent)} events"
        if not compact:
            meta += f" · through {recent[0][0]:%m-%d}"
        parts.append(f'<text x="{width - pad}" y="{meta_y}" class="meta" text-anchor="end"{meta_size}>{meta}</text>')

    offset_x = (chip - 16) // 2
    for i, (day, label, name) in enumerate(recent):
        y = row_top + i * row_h
        kind = event_kind(label)
        max_chars = 30 if compact else 60
        shown = name if len(name) <= max_chars else name[:max_chars - 1] + "…"
        center = y + row_h // 2
        parts += [
            f'<g><title>{day.isoformat()} UTC · {escape(label)} · {escape(name)}</title>',
            f'<path class="row-line" d="M{pad} {y}H{date_right}"/>',
            f'<rect class="chip chip-{kind}" x="{pad}" y="{y + chip_pad}" width="{chip}" height="{chip}" rx="{8 if compact else 8}"/>',
            event_icon(pad + icon_pad, y + chip_pad + icon_pad, label),
            text(kind_x, center + 4, label, f"kind t-{kind}"),
            f'<g clip-path="url(#repo-label)">{text(repo_x, center + 5, shown, repo_class)}</g>',
            f'<text x="{date_right}" y="{center + 4}" class="muted" text-anchor="end">{day.isoformat()[5:]}</text>',
            '</g>',
        ]
    if not recent:
        parts.append(text(pad, row_top + row_h // 2 + 4, "No recent public events", "muted"))
    return svg("GitHub Activity · recent public events", height, parts, width=width)


def activity_grid(daily):
    width, height, pad, gap = 832, 67, 22, 27.5
    cells = []
    for i, (day, count) in enumerate(daily):
        level = "unknown" if count is None else f"l{min(count, 4)}"
        tip = f"{day.isoformat()} UTC · " + ("No data" if count is None else f"{count} events")
        cells.append(f'<rect class="{level}" x="{pad+i*gap:g}" y="17" width="18" height="18" rx="3"><title>{tip}</title></rect>')
    first, last = daily[0][0], daily[-1][0]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Public activity over 29 days">
<title>Public activity over 29 days</title>
<style>
text{{fill:#656d76;font:14px system-ui,sans-serif}}.l0{{fill:#ebedf0}}.l1{{fill:#9be9a8}}.l2{{fill:#40c463}}.l3{{fill:#30a14e}}.l4{{fill:#216e39}}.unknown{{fill:none;stroke:#8b949e;stroke-dasharray:2 2}}
@media(prefers-color-scheme:dark){{text{{fill:#9198a1}}.l0{{fill:#21262d}}.l1{{fill:#0e4429}}.l2{{fill:#006d32}}.l3{{fill:#26a641}}.l4{{fill:#39d353}}}}
</style>
{''.join(cells)}
<text x="{pad}" y="57">{first:%m/%d}</text><text x="{width-pad}" y="57" text-anchor="end">{last:%m/%d}</text>
</svg>
"""


def render(count, projects, daily, recent, today):
    n_repos = str(count) if count is not None else "—"
    summary = svg(f"Repos {n_repos} · {today} UTC", 26,
                  [text(10, 17, f"Repos · {n_repos}", "muted")], width=113)
    result = {"github-profile-summary.svg": summary}
    if daily:
        result["github-activity-grid.svg"] = activity_grid(daily)
    for compact in (False, True):
        for still in (False, True):
            suffix = ("-compact" if compact else "") + ("-still" if still else "")
            result[f"github-public-activity{suffix}.svg"] = activity_card(recent, compact=compact, still=still)
    for name, stars, pushed in projects:
        info = f"★ {stars if stars is not None else '—'}　·　Updated {pushed or '—'}"
        if name == "iSparta-next":
            for still in (False, True):
                suffix = "-still" if still else ""
                result[f"stats/{name}{suffix}.svg"] = isparta.card(
                    False, still, stars=stars if stars is not None else "—", version="—"
                )
        else:
            template = repo_card(name, info)
            result[f"stats/{name}.svg"] = cards.render(name, template, False)
            result[f"stats/{name}-still.svg"] = cards.render(name, template, True)
    return result


HERO_VARIANTS = ("profile-hero.svg", "profile-hero-still.svg",
                 "profile-hero-compact.svg", "profile-hero-compact-still.svg")


def update_hero_metrics(markup, profile):
    for key in ("public_repos", "followers", "following"):
        count = natural(profile.get(key))
        if count is None:
            continue
        pattern = r'(<text class="num" id="metric-' + key + r'" x="\d+" y="\d+">)\d+(</text>)'
        markup, changed = re.subn(pattern, lambda m: f"{m[1]}{count}{m[2]}", markup)
        if changed != 1:
            raise ValueError(f"missing or duplicate hero metric: {key}")
    return markup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "assets")
    args = parser.parse_args()
    today = datetime.now(UTC).date()
    user = get(f"/users/{OWNER}")
    if not isinstance(user, dict) or str(user.get("login", "")).casefold() != OWNER:
        raise ValueError("unexpected public profile response")
    projects = [project(name, get(f"/repos/{OWNER}/{name}", allow_missing=True)) for name in PROJECTS]
    daily, recent = histogram(*events(), today)
    assets = render(natural(user.get("public_repos")), projects, daily, recent, today)
    source_assets = Path(__file__).resolve().parents[1] / "assets"
    for name in HERO_VARIANTS:
        assets[name] = update_hero_metrics((source_assets / name).read_text(encoding="utf-8"), user)
    for name, markup in assets.items():
        target = args.output_dir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(markup, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Public profile generation failed: {error}")
