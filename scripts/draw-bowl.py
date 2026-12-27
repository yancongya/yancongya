from pathlib import Path
import re, random

target = Path("assets/support/beg-bowl.svg")
letters = re.findall(
    r'<g class="c c\d"><path d="([^"]+)"', target.read_text(encoding="utf8")
)
assert len(letters) == 4
ink = "#20372f"
paper = "#fff9e9"
skin = "#ffdaae"
shadow = "#eea475"


def path(d, fill="none", w=3, color=ink):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}"/>'


def group(t, body):
    return f'<g transform="{t}">{body}</g>'


def use(name, x=0, y=0):
    return f'<use xlink:href="#{name}" x="{x}" y="{y}"/>'


def define(name, body):
    return f'<g id="{name}">{body}</g>'


defs = ""
for j in range(3):
    rng = random.Random(j)

    def draw(d, *args):
        return path(
            re.sub(
                r"-?\d+",
                lambda m: str(round(int(m[0]) + rng.uniform(-0.72, 0.72), 1)),
                d,
            ),
            *args,
        )

    # Far side of the grip, behind the porcelain
    grip = draw(
        "M94 119 Q124 98 139 90 L167 68 Q180 59 183 69 L177 89 L256 91 Q270 80 282 69 C294 57 301 64 296 76 Q308 72 304 84 L282 115 L199 137 L152 151 L105 166Z",
        shadow,
        3.5,
    )
    bowl = draw("M181 95 L177 109 Q213 120 252 108 L249 95Z", paper, 3.5)
    bowl += draw("M110 44 C119 94 155 105 209 106 C270 107 301 85 313 43Z", paper, 4)
    bowl += draw("M226 102 Q282 89 294 56 L309 50 Q293 96 226 102Z", "#c8dbcb", 0)
    bowl += draw("M117 58 Q197 86 307 57", "none", 3, "#cd4936")
    bowl += draw("M109 44 C107 16 314 18 314 43 C314 71 111 71 109 44Z", "#d74b32", 3.4)
    bowl += draw("M116 43 C124 25 289 24 307 43 C295 63 130 63 116 43Z", paper, 1.6)
    bowl += draw(
        "M130 44 Q165 32 224 36 M267 83 L278 75 M275 84 L281 79", "none", 1.8, "#829b90"
    )
    bowl += draw(
        "M204 81 C204 73 214 74 215 80 C223 69 235 79 215 94 Q205 87 204 81Z",
        "#df5537",
        2,
    )
    # Palm silhouette runs continuously from wrist to thumb, fingertips and back.
    hand = draw(
        "M69 137 Q102 119 123 98 Q137 83 152 80 C166 76 173 65 182 65 C191 65 192 74 184 82 Q175 92 154 100 Q164 109 189 111 Q209 115 231 112 L256 108 Q270 104 281 94 C294 81 301 89 294 98 L281 113 Q285 118 272 126 L255 136 Q244 143 227 145 L193 151 Q176 155 151 150 Q138 148 120 161 L91 181Z",
        skin,
        3.6,
    )
    hand += draw(
        "M100 158 L142 137 Q161 138 181 144 L228 139 L272 122 Q247 142 219 143 Q172 155 153 147 Q139 146 109 170Z",
        shadow,
        0,
    )
    hand += draw(
        "M152 99 Q141 102 134 114 Q144 105 159 104 L178 113 Q158 110 152 99Z", shadow, 0
    )
    hand += draw("M173 70 Q181 64 187 69 Q185 75 178 78Z", "#fff2d4", 1.45)
    hand += draw(
        "M153 100 Q142 103 136 111 M158 83 Q163 84 165 89 M186 114 Q179 119 171 119 M281 113 Q269 118 258 121 L230 125 M257 130 Q241 135 220 136 M275 101 L278 105 M250 112 L252 117 M215 121 L211 116 M120 132 L129 131 M126 136 L133 135",
        "none",
        1.9,
    )
    hand += draw(
        "M-48 133 Q40 124 83 108 L104 115 Q122 130 127 158 L99 189 L-48 196Z",
        "#36786e",
        4,
    )
    hand += draw(
        "M79 110 L101 102 Q129 117 136 158 L109 172 Q106 137 79 110Z", "#faf2d8", 3.6
    )
    hand += draw(
        "M93 113 Q111 129 118 159 M30 147 L77 126 M60 142 L81 132 M88 159 L95 153",
        "none",
        2,
    )
    defs += define("grip" + str(j), grip + bowl + hand)
for i, d in enumerate(letters):
    defs += (
        f'<g id="letter{i}"><g class="c c{i}"><path d="{d}" fill="{ink}" stroke="{paper}" stroke-width="9" paint-order="stroke"/></g>'
        + path(d, ink, 1.5)
        + "</g>"
    )
poses = [
    (0, 0, 0),
    (0, 0, 0),
    (-3, 2, 1),
    (-8, 5, 2),
    (-12, 6, 2),
    (1, -2, -1),
    (14, -5, -3),
    (19, -7, -3),
    (16, -5, -2),
    (12, 1, 1),
    (11, 3, 2),
    (12, 1, 1),
    (14, -4, -2),
    (18, -7, -3),
    (16, -4, -2),
    (10, 1, 1),
    (6, 3, 2),
    (3, 2, 1),
    (0, 0, 0),
    (0, 0, 0),
]


def frame(i):
    x, y, a = poses[i]
    s = group(f"translate({x} {y}) rotate({a} 111 131)", use("grip" + str(i % 3)))
    if i in (6, 7, 8, 12, 13, 14):
        s += group(
            f"translate({i % 3 * 2} {i % 3})",
            path(
                "M330 16 l7 -10 M337 28 l13 -6 M338 40 l10 1 M98 47 l-12 -6 M100 35 l-6 -8",
                "none",
                4,
                "#e88735",
            ),
        )
    for k in range(4):
        lift = [0, -5, -10, -4, 0][max(0, min(4, i - 4 - k * 2))]
        s += group(
            f"translate({360 + k * 60} {108 + lift}) rotate({[-5, 4, -3, 5][k] + i % 3 - 1} 30 -18)",
            use("letter" + str(k)),
        )
    return s


style = ".pose{visibility:hidden}#p0{visibility:visible}@media (prefers-reduced-motion:no-preference){"
for i in range(len(poses)):
    lo = 100 * i / len(poses)
    hi = 100 * (i + 1) / len(poses)
    style += f"#p{i}{{animation:k{i} 2.5s steps(1,end) infinite}}@keyframes k{i}{{"
    if i:
        style += "0%{visibility:hidden}"
    style += f"{lo:.4f}%{{visibility:visible}}{hi:.4f}%{{visibility:hidden}}}}"
header = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="640" height="180" viewBox="0 0 640 180" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="行行好吧，手捧搪瓷碗">'
target.write_text(
    header
    + "<title>行行好吧</title><style>"
    + style
    + "}</style><defs>"
    + defs
    + "</defs>\n"
    + "\n".join(f'<g class="pose" id="p{i}">{frame(i)}</g>' for i in range(len(poses)))
    + "</svg>",
    encoding="utf8",
    newline="\n",
)
