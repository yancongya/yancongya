from pathlib import Path
from html import escape
import json
from xml.etree import ElementTree as ET


base = Path(__file__).resolve().parent
c = json.loads((base / "project.json").read_text("utf8"))
green = c["accent"]
ink = "#101419"
logo = (base / "logo.svg").read_text("utf8").split(">", 1)[1].rsplit("</svg>", 1)[0]


def mark(x, y, w, animated=False):
    content = logo
    if animated and (base / "logo-motion.svg").exists():
        motion = (
            (base / "logo-motion.svg")
            .read_text("utf8")
            .split(">", 1)[1]
            .rsplit("</svg>", 1)[0]
        )
        content = (
            "<style>.brandStill{display:none}@media(prefers-reduced-motion:reduce){.brandMotion{display:none}.brandStill{display:inline}}</style>"
            f'<g class="brandMotion">{motion}</g><g class="brandStill">{logo}</g>'
        )
    return f'<g transform="translate({x} {y}) scale({w / 1024})">{content}</g>'


def text(x, y, value, size, color="#fafbf6", weight=600, space=0, mono=False):
    family = (
        "Consolas,monospace" if mono else "Segoe UI,Arial,Microsoft YaHei,sans-serif"
    )
    return f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" font-size="{size}" letter-spacing="{space}" fill="{color}" xml:space="preserve">{escape(str(value))}</text>'


def svg_markup(w, h, title, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>{defs}{body}</svg>'
    ET.fromstring(svg)
    return svg


def save(file, w, h, title, body):
    (base / file).write_bytes(svg_markup(w, h, title, body).encode())


defs = """<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#4936a4"/><stop offset=".37" stop-color="#c173ce"/><stop offset=".62" stop-color="#ff9873"/><stop offset="1" stop-color="#ffdc8b"/></linearGradient>
<linearGradient id="lake" x2="0" y2="1"><stop stop-color="#ffae77"/><stop offset="1" stop-color="#9344bd"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#8065e1" stop-opacity=".39"/><stop offset="1" stop-color="#584d9a" stop-opacity="0"/></radialGradient>
<clipPath id="photo"><rect width="400" height="272" rx="20"/></clipPath>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#a9b1db" opacity=".22"/></pattern>
</defs>"""


def art():
    return """<g clip-path="url(#photo)">
    <rect width="400" height="272" fill="url(#sky)"/>
    <circle class="sun" cx="256" cy="122" r="61" fill="#fff39d"/>
    <path fill="#fff" opacity=".52" d="M21 79h128l-79 4zm274-16h87l-62 4zM115 108h106l-55 3z"/>
    <path fill="#ffceaa" d="M111 22l3 13 13 3-13 3-3 13-3-13-13-3 13-3zm222 58l2 8 8 2-8 2-2 8-2-8-8-2 8-2z"/>
    <path fill="#a45197" d="M0 121l68-29 68 48 34-23 62 42 26-9 28 4 89-39 25 11v100H0"/>
    <path fill="#603c92" d="M0 152l44-23 31 6 49 29 27-14 64 32 85-18 100-46v114H0"/>
    <path fill="url(#lake)" d="M0 178h400v94H0z"/>
    <path stroke="#ffe799" stroke-width="4" stroke-linecap="round" d="M213 183h70m-48 8h29m-51 9h54m-41 11h11m-28 9h39m-59 15h23"/>
    <path fill="#332665" d="M0 105l58 42 29 7 92 41L0 211zm400 36l-34 9-38 30-47 16 119 10z"/>
    <path fill="#161935" d="M0 151l64 42 63 15 64 43-56 21H0zm400 10l-46 28-38 12-96 50-85 21h265z"/>
    <path fill="#11142e" d="M60 140l-18 54h36zm-27 11l-18 54h36zm312 25l-14 45h28zm22-29l-17 54h34z"/>
    <path class="scan" d="M1 0v272" stroke="#efffbb" stroke-width="9" opacity="0"/>
    </g>"""


def frames(x, y, scale, angle):
    s = f'<g transform="translate({x} {y}) scale({scale}) rotate({angle} 200 136)">'
    for cl, d, col in [("rear", -15, green), ("mid", -7, "#9485ff")]:
        s += f'<g transform="rotate({d} 200 260)"><rect class="{cl}" width="400" height="272" rx="22" fill="{col}" stroke="#16162a" stroke-width="4"/></g>'
    return (
        s
        + art()
        + '<rect width="400" height="272" rx="20" fill="none" stroke="#ffffff" stroke-opacity=".32" stroke-width="3"/></g>'
    )


def card(zh, still=False, *, stars=None, version=None):
    s = """<style>
    .base{fill:#fafbf8;stroke:#cfd9d1}.copy text{fill:#17231f}.sub text{fill:#46554e}.track{fill:#508200}
    @media(prefers-color-scheme:dark){.base{fill:#151b23;stroke:#303a46}.copy text{fill:#f5f8fa}.sub text{fill:#b7c3cf}.track{fill:ACCENT}}
    .src{opacity:0}
    @keyframes sweep{0%,22%{opacity:0;transform:translateX(0)}25%,63%{opacity:1}65%,100%{opacity:0;transform:translateX(400px)}}
    @keyframes shrink{0%,22%,100%{transform:scaleX(1)}65%,88%{transform:scaleX(.38)}}
    @keyframes src{0%,48%,97%,100%{opacity:1}55%,89%{opacity:0}}
    @keyframes dest{0%,54%,97%,100%{opacity:0}61%,89%{opacity:1}}
    @keyframes rise{0%,14%,100%{transform:translateY(39px)}64%,89%{transform:translateY(0)}}
    @keyframes fan{0%,15%,100%{transform:translate(-12px,-6px)}48%,81%{transform:translate(14px,19px)}}
    @media(prefers-reduced-motion:no-preference){
    .scan,.track,.src,.dest,.sun,.rear,.mid{animation:5.5s ease-in-out infinite}
    .scan{animation-name:sweep}.track{animation-name:shrink;transform-origin:241px 104px}
    .src{animation-name:src}.dest{animation-name:dest}.sun{animation-name:rise}
    .rear,.mid{animation-name:fan}.mid{animation-delay:-.12s}}
    </style>""".replace("ACCENT", green)
    s += '<rect class="base" x=".5" y=".5" width="391" height="125" rx="14"/>' + mark(
        15, 16, 38, animated=not still
    )
    s += (
        '<g class="copy">'
        + text(63, 42, c["name"], 20, weight=700)
        + '</g><g class="sub">'
    )
    s += (
        text(18, 77, c["zh" if zh else "card"], 14, weight=400)
        + text(18, 107, "★ " + str(c["stars"] if stars is None else stars), 13)
        + text(72, 107, version or c["version"], 13, weight=400).replace(
            "<text ", '<text id="release" '
        )
    )
    s += '</g><path d="M361 36l11-11m-11 0h11v11" stroke="#84928e" stroke-width="1.8" fill="none"/>'
    s += frames(241, 24, 0.236, 3)
    s += '<rect x="241" y="102" width="54" height="4" rx="2" fill="#8893a1" opacity=".3"/><rect class="track" x="241" y="102" width="54" height="4" rx="2"/>'
    for cl, label in [("src", c["input"]), ("dest", c["output"])]:
        s += f'<g class="{cl} sub">' + text(303, 108, label, 12, mono=True) + "</g>"
    if still:
        s += "<style>*{animation:none!important}</style>"
    return svg_markup(
        392,
        126,
        c["name"] + " · " + c["zh" if zh else "card"],
        s,
    )


def banner(release):
    h = 432 if release else 640
    y = h // 2
    s = f'<rect width="1280" height="{h}" fill="{ink}"/><circle cx="994" cy="{y}" r="468" fill="url(#halo)"/><rect x="672" width="608" height="{h}" fill="url(#dots)"/>'
    if release:
        s += mark(60, 49, 58) + text(133, 92, c["name"], 39, weight=700, space=-1)
        s += text(60, 222, c["version"], 112, green, 700, -5)
        for j, line in enumerate(c["release"]):
            s += text(66, 303 + j * 50, line, 40, weight=600, space=-1)
        s += frames(801, 85, 0.9, 5)
    else:
        s += mark(67, 77, 88) + text(
            176, 135, c["owner"] + " / " + c["repo"], 25, "#c2c6d1", 400, 0, True
        )
        s += text(62, 299, c["name"], 140, weight=700, space=-5)
        for j, line in enumerate(c["tagline"]):
            s += text(73, 392 + j * 54, line, 46, "#f0f2f5", 500, -1)
        s += text(75, 549, c["formats"], 22, green, 600, 0, True)
        s += frames(753, 172, 1.1, 5)
    # Frame ticks and the playhead share the same alignment as the illustration.
    x = 778 if release else 748
    line = y + (166 if release else 207)
    for j in range(33):
        color = green if j < 13 else "#63647c"
        s += f'<rect x="{x + j * 13}" y="{line}" width="3" height="{15 if j % 4 == 0 else 8}" fill="{color}"/>'
    s += f'<path d="M{x + 148} {line - 12}h16l-8 10z" fill="{green}"/>'
    save("release.svg" if release else "social.svg", 1280, h, c["name"], s)


if __name__ == "__main__":
    for flag in [False, True]:
        for still in (False, True):
            filename = (
                "profile"
                + ("-zh" if flag else "")
                + ("-still" if still else "")
                + ".svg"
            )
            (base / filename).write_bytes(card(flag, still).encode())
        banner(flag)
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        page = b.new_page()
        for key, h in [("release", 432), ("social", 640)]:
            page.set_viewport_size({"width": 1280, "height": h})
            page.goto((base / (key + ".svg")).as_uri())
            out = base / (key + ".png")
            page.screenshot(path=out)
            assert out.stat().st_size < 1000000
        b.close()
