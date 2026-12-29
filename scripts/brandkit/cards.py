from pathlib import Path
from html import escape
import re
from xml.etree import ElementTree as ET

ink = "#141d2e"
paper = "#f0f6ff"
mint = "#76edbc"
gold = "#ffce71"
lilac = "#beabff"


def r(x, y, w, h, c, rad=3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{c}"/>'


def dot(x, y, size, c):
    return f'<circle cx="{x}" cy="{y}" r="{size}" fill="{c}"/>'


def p(d, c="none", stroke="none", width=2):
    return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{width}"/>'


def g(body, tr=""):
    return f'<g transform="{tr}">{body}</g>'


def label(x, y, t, c=ink, size=9):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="700" fill="{c}" font-family="Segoe UI,Arial,sans-serif">{escape(t)}</text>'


logos = {"QuickLook": ("quicklook.svg", 128, 42), "SkillDo": ("skilldo.svg", 1024, 50)}


def render(slug, src, still):
    css = []

    def motion(body, frames, origin="0 0", delay=0):
        if still:
            return body
        key = "anim" + str(len(css))
        css.append(
            f"@keyframes {key}{{{frames}}} .{key}{{transform-origin:{origin};animation:{key} 5.5s ease-in-out {delay - phase}s infinite}}"
        )
        return f'<g class="{key}">{body}</g>'

    def pop(body, x, y, t=30, end=83):
        return motion(
            body,
            f"0%,{t - 10}%,100%{{opacity:0;transform:scale(.65)}}{t}%,{end}%{{opacity:1;transform:scale(1)}}",
            f"{x}px {y}px",
        )

    def tick(x, y):
        return dot(x, y, 9, mint) + p(f"M{x - 4} {y}l3 3 5-6", "none", ink, 2.2)

    def spark(x, y, c):
        return p(f"M{x} {y - 7}q0 7 7 7-7 0-7 7 0-7-7-7 7 0 7-7", c)

    def frame(x, y, w, h):
        return (
            r(x, y, w, h, "#475777", 8)
            + r(x + 1, y + 1, w - 2, h - 2, "#23304a", 7)
            + "".join(
                dot(x + 8 + 6 * j, y + 7, 1.6, color)
                for j, color in enumerate(("#fc9388", gold, mint))
            )
        )

    def quick():
        file = (
            p("M46 14h24l12 12v35H46z", paper)
            + p("M70 14v12h12", "#98b1da")
            + label(64, 48, "PAG")
        )
        s = motion(file, "0%,14%,100%{opacity:1}23%,88%{opacity:0}")
        key = (
            r(32, 77, 64, 16, "#486376", 5)
            + r(32, 74, 64, 15, "#d8ebed", 5)
            + p("M45 80v3h38v-3", "none", "#435965", 1.6)
        )
        s += motion(
            key,
            "0%,10%,23%,79%,94%,100%{transform:none}15%,84%{transform:translateY(3px)}",
        )
        win = frame(10, 3, 108, 65) + r(15, 16, 98, 47, "#354160", 4)
        art = (
            p("M64 18Q64 39 85 39Q64 39 64 60Q64 39 43 39Q64 39 64 18", "#abeac4")
            + dot(49, 26, 4, gold)
            + dot(81, 53, 3, lilac)
        )
        win += motion(
            art,
            "0%,20%{transform:rotate(-120deg)}80%,100%{transform:rotate(180deg)}",
            "64px 39px",
        )
        return s + pop(win, 64, 41, 26, 81)

    def skill():
        s = ""
        for j, y in enumerate((9, 38, 67)):
            s += p(f"M40 48H59V{y + 10}H87", "none", "#547b86", 2)
            packet = dot(45, 48, 3, mint)
            s += (
                motion(
                    packet,
                    f"0%,12%,60%,100%{{opacity:0}}15%{{opacity:1;transform:none}}24%{{transform:translateX(14px)}}37%{{transform:translate(14px,{y - 38}px)}}48%,56%{{opacity:1;transform:translate(40px,{y - 38}px)}}",
                    delay=-j * 0.28,
                )
                if not still
                else ""
            )
            s += (
                r(80, y, 40, 22, "#455673", 6)
                + r(81, y + 1, 38, 20, "#1c2b40", 5)
                + p(f"M86 {y + 7}l4 4-4 4m6 0h5", "none", paper, 1.8)
            )
            s += pop(tick(111, y + 10), 111, y + 10, 56 - j * 5)
        card = (
            r(6, 24, 37, 44, "#3f8d85", 6)
            + r(11, 29, 37, 44, mint, 6)
            + p("M20 42l8 8-8 8m11 0h8", "none", ink, 3.5)
        )
        return s + motion(
            card,
            "0%,12%,76%,100%{transform:none}25%,54%{transform:translateY(-4px) rotate(-6deg)}",
            "27px 50px",
        )

    def chat():
        s = ""
        for j, (x, y, c, w) in enumerate(
            [(6, 11, "#cee4fb", 53), (46, 35, "#8fe694", 70), (13, 59, "#cee4fb", 56)]
        ):
            b = (
                r(x, y, w, 19, c, 7)
                + p(f"M{x + 5} {y + 13}l-3 10 13-7", c)
                + r(x + 9, y + 6, w - 18, 2, "#395662")
                + r(x + 9, y + 11, w - 30, 2, "#395662")
            )
            s += (
                motion(
                    b,
                    f"0%,{j * 8 + 1}%{{opacity:0;transform:translateY(8px)}}{10 + j * 8}%,38%{{opacity:1;transform:none}}57%,100%{{opacity:0;transform:translate({46 - x}px,{40 - y}px) scale(.55)}}",
                )
                if not still
                else ""
            )
        sheet = (
            r(28, 10, 72, 76, "#5fb886", 9)
            + r(24, 6, 72, 76, paper, 9)
            + r(34, 17, 32, 5, "#33485e")
        )
        for j in range(3):
            y = 36 + 14 * j
            sheet += p(f"M34 {y}l3 3 5-6", "none", "#1c9664", 2.1) + r(
                48, y - 1, 40 - j * 5, 3, "#667c93"
            )
        return s + pop(
            sheet + spark(98, 16, mint) + spark(109, 28, gold), 64, 46, 54, 93
        )

    def cleanup():
        s = r(10, 74, 108, 13, "#425069", 6) + r(15, 78, 98, 5, ink)
        s += motion(
            r(15, 78, 98, 5, "#ffad6c"),
            "0%,17%,100%{transform:scaleX(1)}63%,87%{transform:scaleX(.26)}",
            "15px 80px",
        )
        for j in range(5):
            x = 36 + 15 * j
            chip = r(
                x,
                51 - (j % 2) * 8,
                11,
                16 + (j % 2) * 8,
                ["#788aa7", "#ad9be0", "#ffb673"][j % 3],
            )
            if not still:
                s += motion(
                    chip,
                    "0%,22%{opacity:1;transform:none}36%,91%{opacity:0;transform:translate(14px,-20px) rotate(32deg)}100%{opacity:1}",
                    f"{x}px 57px",
                    j * 0.38,
                )
        broom = (
            p("M24 47L53 9", "none", "#e1aa7a", 7)
            + p("M23 36l18 13-10 18H3Q16 58 23 36", gold)
            + p("M21 40l17 12", "none", "#e5794a", 6)
            + p("M20 56l-6 9m13-8-4 8", "none", "#bc723b", 2)
        )
        s += motion(
            broom,
            "0%,11%,100%{transform:none}64%,78%{transform:translateX(62px) rotate(8deg)}88%{transform:translate(50px,-9px)}",
            "28px 54px",
        )
        return s + pop(
            spark(53, 43, gold) + spark(74, 29, paper) + spark(65, 59, mint), 64, 40, 69
        )

    def vault():
        s = p(
            "M64 4L99 15V42Q99 75 64 91Q29 75 29 42V15Z", "#345fad", "#8fc8ff", 2.5
        ) + p("M64 11L92 20V42Q92 68 64 83Z", "#274a8c")
        s += motion(
            p("M51 45V34a13 13 0 0 1 26 0v11", "none", paper, 6),
            "0%,22%,82%,100%{transform:none}38%,69%{transform:translateY(-9px) rotate(26deg)}",
            "77px 42px",
        )
        s += r(43, 39, 42, 29, "#b8dbff", 7)
        s += (
            motion(
                dot(64, 51, 4, ink) + r(62, 51, 4, 10, ink),
                "0%,28%,82%,100%{opacity:1}37%,72%{opacity:0}",
            )
            if not still
            else ""
        )
        return (
            s
            + pop(p("M54 52l7 7 13-13", "none", "#154781", 4), 64, 52, 45, 70)
            + pop(spark(104, 25, gold) + spark(20, 58, "#90cdfd"), 64, 48, 53, 73)
        )

    def swarm():
        s = frame(11, 10, 106, 76)
        blocks = [
            r(18, 25, 92, 22, "#bba7ff", 4)
            + r(24, 31, 41, 4, ink)
            + r(24, 39, 26, 2, "#655486"),
            r(18, 52, 42, 27, "#498590", 4) + dot(39, 65, 8, mint),
            r(65, 52, 45, 27, "#765998", 4)
            + r(71, 59, 31, 4, paper)
            + r(71, 68, 23, 3, lilac),
        ]
        for j, (x, y, dx, dy, col) in enumerate(
            [(94, 40, 25, -34, lilac), (38, 68, -36, -42, mint), (90, 67, 23, 10, gold)]
        ):
            s += pop(blocks[j], x, y, 29 + j * 15)
            cur = p(f"M{x} {y}l5 19 4-8 9-3Z", col, ink, 1.5)
            s += motion(
                cur,
                f"0%,10%,100%{{transform:translate({dx}px,{dy}px)}}{25 + j * 15}%{{transform:none}}{29 + j * 15}%{{transform:scale(.78)}}{34 + j * 15}%,81%{{transform:none}}",
                f"{x}px {y}px",
            )
        return s

    def duik():
        s = p("M15 84H113", "none", "#69798b") + p(
            "M16 70Q65 -45 114 51", "none", "#758094", 1.5
        )
        for x, y in [(16, 70), (114, 51), (47, 20)]:
            s += dot(x, y, 3, gold)

        def bone(x, y):
            return (
                p(f"M0 0L{x - 3} {y + 5}L{x} {y}L{x + 3} {y - 5}Z", "#ffb54f", gold, 2)
                + dot(x, y, 6, ink)
                + dot(x, y, 3, gold)
            )

        arm = (
            bone(31, -22)
            + r(25, -28, 12, 12, "none")
            + p("M31-34l12 12-12 12-12-12z", "none", mint, 2)
        )
        arm = motion(
            arm,
            "0%,12%,100%{transform:rotate(33deg)}40%,64%{transform:rotate(-38deg)}",
            "0 0",
        )
        rig = (
            bone(12, -37)
            + g(arm, "translate(12 -37)")
            + dot(0, 0, 8, gold)
            + dot(0, 0, 4, ink)
        )
        return s + g(
            motion(
                rig,
                "0%,12%,100%{transform:rotate(42deg)}40%,64%{transform:rotate(-21deg)}",
                "0 0",
            ),
            "translate(51 80)",
        )

    projects = [
        (
            "QuickLook.Plugin.PluginManager",
            "QuickLook",
            "Preview PAG, SVGA & video",
            "空格预览 PAG、SVGA 和视频",
            quick,
        ),
        (
            "skilldo",
            "SkillDo",
            "Sync skills across AI tools",
            "跨工具同步 AI 技能",
            skill,
        ),
        (
            "wechat-mcp-macos",
            "WeChat MCP",
            "Summarize chats on Mac",
            "搜索和整理微信聊天记录",
            chat,
        ),
        (
            "mac-dev-cleanup",
            "mac-dev-cleanup",
            "Clear Mac dev caches",
            "清理 Mac 开发缓存",
            cleanup,
        ),
        (
            "bitwardenagents",
            "Bitwarden Agents",
            "Vault access for AI agents",
            "让 AI 助手访问密码库",
            vault,
        ),
        (
            "swarm-builder",
            "swarm-builder",
            "Build pages with cursors",
            "用一群光标搭建网页",
            swarm,
        ),
        (
            "duik-zh",
            "Duik Docs",
            "Rigging in After Effects",
            "AE 角色绑定中文教程",
            duik,
        ),
    ]

    idx = next(i for i, item in enumerate(projects) if item[0] == slug)
    _, title, desc, _, draw = projects[idx]
    icon = src[src.index('<g transform="translate(17 17)"') : src.index("</g>") + 4]
    if title in logos:
        path, side, w = logos[title]
        logo = (
            Path(__file__)
            .with_name(path)
            .read_text("utf8")
            .split(">", 1)[1]
            .split("</svg>")[0]
        )
        icon = g(logo, f"translate({35 - w / 2} {35 - w / 2}) scale({w / side})")
    stars = re.search(r"★ (?:\d+|—)", src)[0]

    phase = (idx + 1) * 0.67
    meta = re.search(r'Updated [^<"]+', src)[0]
    demo = draw()
    head = src.split('<g transform="translate(17 17)"')[0]
    head = head.replace("text{", "text:where(:not([fill])){")
    head = re.sub(
        r"<title>.*?</title>", f"<title>{escape(title + ' · ' + desc)}</title>", head
    )
    titleSize = 17 if len(title) > 14 else 19
    body = (
        icon
        + f'<text x="63" y="42" font-size="{titleSize}" font-weight="700">{title}</text>'
    )
    body += f'<text class="desc" x="18" y="77" font-size="14">{escape(desc)}</text><text class="meta" x="18" y="107" font-size="13">★ {stars[2:]}</text><text class="meta" x="72" y="107" font-size="13" id="release">{meta}</text>'
    body += p("M361 36l11-11m-11 0h11v11", "none", "#84928e", 1.8)
    svg = (
        head
        + "<style>"
        + "".join(css)
        + "</style>"
        + body
        + '<g stroke-linejoin="round" stroke-linecap="round" transform="translate(221 15)">'
        + demo
        + "</g></svg>"
    )
    ET.fromstring(svg)
    return svg
