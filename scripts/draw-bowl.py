"""Draw both sides of the transparent support strip using the profile mascot."""

from pathlib import Path
import random
import re

target = Path("assets/support/beg-bowl.svg")
# Based on the original yancongya_IP 羡慕 and 来了来了 animation cels.
defs = """<linearGradient id="leek" x1="0" y1="125" x2="0" y2="291" gradientUnits="userSpaceOnUse">
<stop stop-color="#d7ef5d"/><stop offset=".48" stop-color="#e5f58a"/><stop offset="1" stop-color="#fff"/>
</linearGradient>
<g id="duck" stroke-width="8">
<path d="M316 122L396 92Q430 123 433 150Q390 178 328 243Z" fill="#b4d441"/>
<path d="M138 394 Q144 347 164 283 C178 251 143 138 126 62 Q152 33 221 35 L223 107 Q239 50 257 16 Q347 2 429 79 C394 131 325 227 326 287 Q327 326 349 395 Q368 457 314 472 Q237 491 171 467 Q125 452 138 394Z" fill="url(#leek)"/>
<path d="M195 40 L217 39 L219 109 L204 162Z" fill="#b5d342" stroke="none"/>
<path d="M224 101 Q205 170 204 236" fill="none"/>
<g fill="#ff98ba" stroke="none"><ellipse cx="158" cy="309" rx="15" ry="10"/><ellipse cx="295" cy="309" rx="15" ry="10"/></g>
<g fill="#ffea70" stroke-width="6">
<path d="M202 336 C195 365 256 361 248 337Z"/>
<path d="M263 342 C265 331 261 316 270 314 C246 285 194 290 180 319 C171 338 191 345 211 341 Q225 339 235 343"/>
<path d="M272 307 Q251 333 273 354" fill="none"/>
</g></g>
<g id="sit" stroke-width="4">
<path d="M8 208 Q107 230 306 304" stroke="#99968c" stroke-width="2.5" fill="none"/>
<path fill="#ffae00" d="M106 244 Q96 246 91 260 L81 258 Q66 257 67 268 Q84 279 109 273 L126 253 M149 251 L142 270 Q121 264 118 280 Q144 292 162 280 L170 252Z"/>
<path fill="#777873" d="M193 244 Q186 192 222 183 L243 191 L263 181 L285 201 Q290 243 270 277 Q251 300 216 280 Q197 270 193 244Z"/>
<path fill="#525450" stroke="none" d="M200 220 Q211 266 267 271 Q241 302 206 271 Q191 251 200 220"/>
<path d="M238 208 L273 222 L265 245 L229 232Z" fill="#f1ebd9" stroke-width="3"/>
<path d="M241 205 l-3 10 M256 210 l-4 10 M268 217 l-4 10 M225 222 l11 4 M238 230 l-3 10 M253 235 l-4 10 M265 234 l9 3 M219 190 l11 10 M263 185 l-6 12" fill="none" stroke-width="2.8"/>
</g>
<g id="cup" stroke-width="3.6">
<path d="M-4 259 Q0 279 8 287 Q30 293 47 285 L54 258" fill="#fcf9ee"/>
<ellipse cx="25" cy="258" rx="29" ry="7.8" fill="#fffdf8"/>
<path d="M2 258 Q13 253 30 255 M38 281 l6 -9 M34 282 l5 -7" stroke-width="1.7" fill="none"/>
</g>"""
for j in range(3):
    rng = random.Random(j)

    def ink(d, w=2, fill="none", opacity=1):
        d = re.sub(
            r"-?\d+", lambda m: str(round(int(m[0]) + rng.uniform(-0.45, 0.45), 1)), d
        )
        return f'<path d="{d}" fill="{fill}" stroke-width="{w}" opacity="{opacity}"/>'

    def hatch(x, y, dx, dy, n, step, weight=0.75):
        return "".join(
            ink(
                f"M{x + i * step} {y + round(i * dy / n)} l{dx} {dy}",
                weight,
                "none",
                rng.choice([0.38, 0.59, 0.8]),
            )
            for i in range(n)
        )

    art = ink(
        "M-32 111 L27 84 Q23 70 34 59 L49 46 Q56 40 63 44 L77 62 L97 89 Q86 88 75 94 Q66 104 45 98 L-31 154",
        2.2,
        "white",
    )
    art += ink("M-8 133 L43 95 Q62 101 73 86 L82 90 Q67 104 44 98Z", 0.6, "#777")
    for k in range(26):
        art += ink(f"M{k * 2 - 7} {128 - round(k * 1.42)} l-4 -5", 0.85, "none", 0.68)
    art += ink("M88 86 L93 98 Q99 104 124 96 Q143 90 140 78Z", 2.3, "white")
    art += ink("M94 93 Q120 97 139 81 L137 86 Q115 99 94 97Z", 1, "#555")
    art += ink("M53 57 Q57 83 87 90 C115 94 160 81 161 38Z", 2.4, "white")
    art += ink("M55 60 Q61 88 100 90 Q69 82 74 57Z", 0, "#aaa")
    art += ink("M55 59 Q59 79 86 88 L69 78 L64 59Z", 0.9, "#222")
    art += ink("M84 88 Q132 92 154 61 M116 86 Q145 78 156 57", 0.9)
    for k in range(12):
        art += ink(
            f"M{161 - round(k * 0.24 + k * k * 0.08)} {39 + k * 3} l{-6 - k % 5} {3 + k % 3}",
            1.1,
            "none",
            0.85,
        )
    art += hatch(56, 61, 15, 11, 9, 2) + hatch(60, 76, 16, -9, 6, 2)
    art += ink("M50 47 C77 26 139 13 158 32 C173 46 85 67 55 57Z", 2.4, "white")
    art += ink("M54 45 L73 59 L84 57 L64 39Z", 0, "#ccc")
    art += hatch(65, 38, 10, 9, 10, 3, 0.56)
    art += ink("M68 59 Q129 56 156 41 M96 28 Q124 19 147 26", 0.95)
    # A single curled grip. The rim disappears behind the thumb.
    art += ink(
        "M27 83 Q24 69 36 57 L48 46 Q54 41 59 46 L67 54 Q67 58 59 58 L54 55 Q59 64 55 71 Q54 77 46 80 Q54 81 60 78 L76 91 Q69 104 46 98",
        2.1,
        "white",
    )
    art += ink(
        "M47 80 Q59 76 52 57 Q59 65 62 74 L77 88 L66 91 Q63 82 47 80Z", 1, "#333"
    )
    art += ink("M44 81 Q53 80 51 70 M48 59 L54 54 M56 48 L61 53 M29 85 L32 87", 1.25)
    art += (
        hatch(42, 78, 9, -6, 7, 2)
        + hatch(50, 59, 6, 6, 6, 1)
        + hatch(45, 92, 6, 4, 11, 2)
    )
    defs += f'<g id="grip{j}" stroke="#111">{art}</g>'
poses = [
    (0, 0, 0),
    (0, 0, 0),
    (0, 0, 0),
    (-2, 2, 1),
    (-4, 3, 1),
    (1, -1, -1),
    (5, -3, -3),
    (7, -4, -3),
    (6, -3, -2),
    (4, 1, 1),
    (4, 2, 2),
    (4, 1, 1),
    (6, -2, -2),
    (7, -3, -3),
    (5, -1, -1),
    (3, 1, 1),
    (1, 1, 1),
    (0, 0, 0),
    (0, 0, 0),
    (0, 0, 0),
]


def frame(i):
    x, y, a = poses[i]
    j = i % 3 if 3 <= i <= 16 else 0
    blink = i in (8, 9)
    reach = [0, 0, 0, 1, 3, 6, 10, 12, 12, 11, 10, 8, 5, 3, 1, 0, 0, 0, 0, 0][i]
    gaze = -5 if 3 <= i <= 14 else 0
    eyes = '<path d="M177 279 q12 5 25 0 M249 279 q15 4 27 -3" fill="none" stroke-width="5"/>'
    for cx in (187, 265):
        if blink:
            eyes += (
                f'<path d="M{cx - 10} 290 q9 4 20 -2" fill="none" stroke-width="5"/>'
            )
        else:
            eyes += f'<ellipse cx="{cx + gaze}" cy="290" rx="11" ry="6.5" fill="#080808" stroke="none" transform="rotate({-18 if cx == 187 else 18} {cx} 290)"/>'
    return f"""<g transform="translate(0 11)"><use xlink:href="#grip{j}" transform="translate({x} {y}) rotate({a} 26 83)"/></g>
    <g transform="translate(677 0) scale(.55)" stroke="#080808" stroke-width="4">
    <use xlink:href="#sit"/>
    <g transform="translate({-reach * 0.48} {reach * 0.48}) rotate({-3 - reach * 0.3} 144 248) scale(.56)">
    <use xlink:href="#duck"/>{eyes}
    <path d="M149 358 Q117 391 {104 - reach * 2} {425 + reach} Q{89 - reach * 2} {454 + reach} {123 - reach * 2} {451 + reach} Q158 446 179 402 M288 374 Q234 384 206 433 Q192 458 222 455 Q269 447 302 422" fill="white" stroke-width="8"/>
    </g>
    <use xlink:href="#cup"/>
    </g>"""


style = ".pose{visibility:hidden}#p0{visibility:visible}@media (prefers-reduced-motion:no-preference){"
for i in range(len(poses)):
    lo = 100 * i / len(poses)
    hi = 100 * (i + 1) / len(poses)
    style += f"#p{i}{{animation:k{i} 2.5s steps(1,end) infinite}}@keyframes k{i}{{"
    if i:
        style += "0%{visibility:hidden}"
    style += f"{lo:.4f}%{{visibility:visible}}{hi:.4f}%{{visibility:hidden}}}}"
header = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="846" height="168" viewBox="0 0 846 168" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="手捧碗与坐在补丁袋旁的烟囱鸭">'
target.write_text(
    header
    + "<title>烟囱鸭</title><style>"
    + style
    + "}</style><defs>"
    + defs
    + "</defs>\n"
    + "\n".join(f'<g class="pose" id="p{i}">{frame(i)}</g>' for i in range(len(poses)))
    + "</svg>",
    encoding="utf8",
    newline="\n",
)
