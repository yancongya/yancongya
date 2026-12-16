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

OWNER = "yancongya"
PROJECTS = ("QuickLook.Plugin.PluginManager", "skilldo", "compressO", "iSparta-next",
            "AppMarket", "RustWTM", "Eagle2Ae", "scroll-casebook")
EVENT_LABELS = {
    "PushEvent": "推送", "PullRequestEvent": "拉取请求", "IssuesEvent": "议题",
    "IssueCommentEvent": "议题评论", "PullRequestReviewEvent": "拉取请求审阅",
    "PullRequestReviewCommentEvent": "审阅评论", "CreateEvent": "创建引用",
    "DeleteEvent": "删除引用", "ReleaseEvent": "发布", "ForkEvent": "Fork", "WatchEvent": "标星",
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
        label = EVENT_LABELS.get(kind, "其他公开事件") if isinstance(kind, str) else "其他公开事件"
        payload = row.get("payload")
        if kind == "CreateEvent" and isinstance(payload, dict):
            ref_type = payload.get("ref_type")
            if isinstance(ref_type, str):
                label = {"repository": "创建仓库", "branch": "创建分支", "tag": "创建标签"}.get(ref_type, label)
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


REPO_CARDS = {
    "QuickLook.Plugin.PluginManager": ("插件管理器", "QuickLook 扩展", "#26754e", "#91d1ac"),
    "skilldo": ("skilldo", "AI Agent Skills", "#584099", "#c9adff"),
    "iSparta-next": ("iSparta-next", "动图转换", "#26754e", "#91d1ac"),
    "Eagle2Ae": ("Eagle2Ae", "AE 素材工作流", "#805618", "#edc681"),
    "scroll-casebook": ("刷案簿", "日报与视频研读", "#584099", "#c9adff"),
    "compressO": ("compressO", "媒体压缩 · fork", "#53606b", "#b2c0cb"),
    "RustWTM": ("RustWTM", "Windows 系统 · fork", "#53606b", "#b2c0cb"),
    "AppMarket": ("AppMarket", "安卓应用源 · fork", "#53606b", "#b2c0cb"),
}


def repo_card(name, info):
    title, tag, light, dark = REPO_CARDS[name]
    label = f"{title} · {tag} · {info}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 186 94" width="186" height="94" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<style>
  .panel{{fill:#f8faf7;stroke:#d3ded8}}text{{fill:#1c2923;font-family:system-ui,"Microsoft YaHei UI","PingFang SC",sans-serif}}
  .name{{font-size:19px;font-weight:750}}.tag{{fill:{light};font-size:12px;font-weight:650}}
  .meta{{fill:#53655c;font:11.5px system-ui,sans-serif}}.edge{{stroke:#dce6e0}}.arrow{{stroke:{light};fill:none}}
  @media(prefers-color-scheme:dark){{
    .panel{{fill:#16221c;stroke:#3a4f44}}text{{fill:#eef6ee}}.tag{{fill:{dark}}}
    .meta{{fill:#b9cbbf}}.edge{{stroke:#364b40}}.arrow{{stroke:{dark}}}
  }}
</style>
<rect class="panel" x=".5" y=".5" width="185" height="93" rx="9"/>
<text x="12" y="20" class="tag">{escape(tag)}</text>
<path class="arrow" d="M160 17h12m-5-4 5 4-5 4" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
<text x="12" y="47" class="name">{escape(title)}</text>
<path class="edge" d="M12 59h162"/>
<text x="12" y="77" class="meta">{escape(info)}</text>
</svg>
"""


def event_icon(x, y, label):
    if label == "标星":
        shape = '<path fill="#d79a23" d="m8 0 2.3 4.9 5.4.7-4 3.8 1 5.4L8 12.2 3.3 14.8l1-5.4-4-3.8 5.4-.7Z"/>'
    elif label == "Fork":
        shape = ('<g fill="none" class="event-fork" stroke-width="1.6">'
                 '<path d="M4 5v1a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V5M8 8v3"/>'
                 '<circle cx="4" cy="3" r="2"/><circle cx="12" cy="3" r="2"/>'
                 '<circle cx="8" cy="13" r="2"/></g>')
    elif label.startswith("创建"):
        shape = '<path class="event-create" d="M8 0q1.3 6.7 8 8-6.7 1.3-8 8Q6.7 9.3 0 8 6.7 6.7 8 0Z"/>'
    else:
        shape = '<circle class="event-other" cx="8" cy="8" r="3.2"/>'
    return f'<g transform="translate({x} {y})" aria-hidden="true">{shape}</g>'


def activity_card(recent, *, compact=False, still=False):
    width, pad = (496, 18) if compact else (832, 24)
    art = "report-scout-still.svg" if still else "report-scout.svg"
    source = (Path(__file__).resolve().parents[1] / "assets" / art).read_text(encoding="utf-8")
    illustration = source.split(">", 1)[1].rsplit("</svg>", 1)[0]
    illustration = re.sub(r"<title\\b[^>]*>[^<]*</title>", "", illustration, count=1)
    duck_x, duck_y, scale = (368, -15, .39) if compact else (654, -17, .51)
    activity = [
        '<style>.event-fork{stroke:#79c0ff}.event-create{fill:#d2a8ff}.event-other{fill:#8b949e}'
        '.row-line{stroke:#30363d}.event-kind{font-size:14px;font-weight:650}'
        '@media(prefers-color-scheme:light){.event-fork{stroke:#0969da}'
        '.event-create{fill:#8250df}.row-line{stroke:#d8dee4}}</style>',
        '<defs><filter id="mascot-white-outline" x="-25%" y="-25%" width="150%" height="150%" color-interpolation-filters="sRGB"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="expanded"/><feFlood flood-color="#fff" result="white"/><feComposite in="white" in2="expanded" operator="in" result="edge"/><feMerge><feMergeNode in="edge"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
        text(pad, 36, "公开活动", "heading"),
        f'<g class="activity-mascot" filter="url(#mascot-white-outline)" transform="translate({duck_x} {duck_y}) scale({scale})" aria-hidden="true">{illustration}</g>',
    ]
    for i, label in enumerate(("标星", "Fork", "创建")):
        x = pad + 73*i
        activity += [event_icon(x, 51, label), text(x+22, 64, label, "muted")]

    row_top = 91 if compact else 109
    date_x = width - pad - 45
    repo_x = pad + 119
    activity.append(f'<defs><clipPath id="repo-label"><rect x="{repo_x}" y="{row_top}"'
                    f' width="{date_x-repo_x-16}" height="350"/></clipPath></defs>')
    for i, (day, label, name) in enumerate(recent):
        y = row_top+i*31
        # Reserve a clear date column and preserve the full repository in the title.
        max_chars = 32 if compact else 65
        shown = name if len(name) <= max_chars else name[:max_chars-1] + "…"
        activity += [f'<g><title>{day.isoformat()} UTC · {escape(label)} · {escape(name)}</title>',
                     f'<path class="row-line" d="M{pad} {y}H{width-pad}"/>',
                     event_icon(pad, y+8, label), text(pad+24, y+21, label, "event-kind"),
                     f'<g clip-path="url(#repo-label)">{text(repo_x, y+21, shown)}</g>',
                     text(date_x, y+21, day.isoformat()[5:], "muted"), '</g>']
    if not recent:
        activity.append(text(pad, row_top+22, "没有可确认的近期公开事件", "muted"))
    return svg("GitHub 公开活动 · 标星、Fork、创建和其他近期事件", row_top+max(1, len(recent))*31+10,
               activity, width=width)


def activity_grid(daily):
    width, height, pad, gap = 832, 67, 22, 27.5
    cells = []
    for i, (day, count) in enumerate(daily):
        level = "unknown" if count is None else f"l{min(count, 4)}"
        tip = f"{day.isoformat()} UTC · " + ("覆盖不足" if count is None else f"{count} 条")
        cells.append(f'<rect class="{level}" x="{pad+i*gap:g}" y="17" width="18" height="18" rx="3"><title>{tip}</title></rect>')
    first, last = daily[0][0], daily[-1][0]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="近 29 个完整 UTC 日 · 公开活动热度">
<title>近 29 个完整 UTC 日 · 公开活动热度</title>
<style>
text{{fill:#656d76;font:14px system-ui,sans-serif}}.l0{{fill:#ebedf0}}.l1{{fill:#9be9a8}}.l2{{fill:#40c463}}.l3{{fill:#30a14e}}.l4{{fill:#216e39}}.unknown{{fill:none;stroke:#8b949e;stroke-dasharray:2 2}}
@media(prefers-color-scheme:dark){{text{{fill:#9198a1}}.l0{{fill:#21262d}}.l1{{fill:#0e4429}}.l2{{fill:#006d32}}.l3{{fill:#26a641}}.l4{{fill:#39d353}}}}
</style>
{''.join(cells)}
<text x="{pad}" y="57">{first:%m/%d}</text><text x="416" y="57" text-anchor="middle">近 29 天 · 虚线为覆盖不足</text><text x="{width-pad}" y="57" text-anchor="end">{last:%m/%d}</text>
</svg>
"""


def render(count, projects, daily, recent, today):
    n_repos = str(count) if count is not None else "未确认"
    summary = svg(f"公开仓库 {n_repos} · {today} UTC", 26,
                  [text(10, 17, f"公开仓库 · {n_repos}", "muted")], width=113)
    result = {"github-profile-summary.svg": summary}
    if daily:
        result["github-activity-grid.svg"] = activity_grid(daily)
    for compact in (False, True):
        for still in (False, True):
            suffix = ("-compact" if compact else "") + ("-still" if still else "")
            result[f"github-public-activity{suffix}.svg"] = activity_card(recent, compact=compact, still=still)
    for name, stars, pushed in projects:
        info = f"★ {stars if stars is not None else '未确认'}　·　推送 {pushed or '未确认'}"
        result[f"stats/{name}.svg"] = repo_card(name, info)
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
