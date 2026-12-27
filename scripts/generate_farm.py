import random
import time
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

URL = "https://github.com/users/yancongya/contributions"
TARGET = Path(__file__).resolve().parents[1] / "assets/contribution-farm.svg"


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "td" and "data-date" in data:
            day = date.fromisoformat(data["data-date"]).isoformat()
            level = int(data.get("data-level", "-1"))
            if day in self.days or level not in range(5):
                raise ValueError("Invalid contribution cell " + day)
            self.days[day] = level


def parse_calendar(html):
    parser = Calendar()
    parser.feed(html)
    parser.close()
    keys = sorted(parser.days)
    if (
        len(keys) not in (365, 366)
        or (date.fromisoformat(keys[-1]) - date.fromisoformat(keys[0])).days
        != len(keys) - 1
    ):
        raise ValueError(f"Incomplete public calendar ({len(keys)} dates)")
    return {k: parser.days[k] for k in keys[-365:]}


def fetch():
    for attempt in range(3):
        try:
            with urlopen(
                Request(
                    URL,
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; yancongya-profile)"
                    },
                ),
                timeout=25,
            ) as response:
                return parse_calendar(response.read().decode())
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def render(days):
    ordered = sorted(days.items())
    offset = (date.fromisoformat(ordered[0][0]).weekday() + 1) % 7
    rng = random.Random(68)
    out = []
    add = out.append

    def box(x, y, w, h, c, r=0):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'

    def path(d, c):
        return f'<path d="{d}" fill="{c}"/>'

    def at(x, y, body, s=1):
        return f'<g transform="translate({x} {y}) scale({s})">{body}</g>'

    def use(n, x, y, s=1):
        return f'<use xlink:href="#{n}" transform="translate({x} {y}) scale({s})"/>'

    add("""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="960" height="332" viewBox="0 0 960 332" role="img" aria-label="Scallion Duck's contribution farm">
    <title>Scallion Duck - {active} active days</title>
    <style>
    @keyframes drift{to{transform:translateX(1100px)}}
    @keyframes spin{to{transform:rotate(360deg)}}
    @keyframes stroll{0%,100%{transform:translateX(-446px)}50%{transform:translateX(684px)}}
    @keyframes turn{0%,49.99%{transform:scaleX(-1)}50%,99.99%{transform:scaleX(1)}100%{transform:scaleX(-1)}}
    @keyframes bounce{0%,100%{transform:translateY(0) rotate(-1deg)}50%{transform:translateY(-3px) rotate(1deg)}}
    @keyframes step{0%,100%{transform:translate(-3px,0)}50%{transform:translate(4px,-3px)}}
    @keyframes blink{0%,91%,97%,100%{transform:scaleY(1)}94%{transform:scaleY(.08)}}
    @keyframes outbound{0%,49.999%{opacity:1}50%,100%{opacity:0}}
    @keyframes inbound{0%,49.999%{opacity:0}50%,100%{opacity:1}}
    .swoosh,.strain,.pant,.happy{opacity:0}
    @keyframes reap{
    0%,100%{transform:rotate(0deg)}
    32%{transform:translate(2px,-2px) rotate(19deg)}
    43%{transform:translate(1px,-2px) rotate(18deg)}
    62%{transform:translate(-2px,2px) rotate(-5deg)}
    77%{transform:translate(1px,1px) rotate(-3deg)}}
    @keyframes swish{0%,49%,72%{opacity:0}50%{opacity:1}}
    @keyframes normalFace{0%,61%,74%{opacity:1}56%,66%,79%{opacity:0}}
    @keyframes effort{0%,61%,74%,92%{opacity:0}56%,66%,79%{opacity:1}}
    @keyframes relief{0%{opacity:0}92%{opacity:1}}
    @keyframes drip{0%{opacity:0;transform:translate(0,-16px)}20%{opacity:1}78%{opacity:1}100%{opacity:0;transform:translate(28px,72px)}}
    @keyframes swing{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(6deg)}}
    @keyframes fall{from{stroke-dashoffset:26}to{stroke-dashoffset:0}}
    @keyframes glow{0%,100%{opacity:.08}50%{opacity:1}}
    @keyframes flutter{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.25)}}
    @keyframes float{0%,100%{transform:translate(0,0)}50%{transform:translate(28px,-16px)}}
    .sun,.moon{transform:translate(730px,45px)}.walk{transform:translateX(0px)}.water,.harvest,.wet,.pop,.tally{opacity:0}.plant{transform-origin:8px 14px}
    @media(prefers-reduced-motion:reduce){.sun{display:none}}
    @media(prefers-reduced-motion:no-preference){
    .cloud{animation:drift 80s linear infinite}.mill{animation:spin 14s linear infinite}
    .walk{animation:stroll 28s steps(252,end) infinite}.turn{animation:turn 28s linear infinite}

    .body{animation:weight .6666667s steps(1) infinite}

    .face{animation:nod .6666667s steps(1) infinite;transform-origin:220px 305px}
    .tilt{animation:tilt 1.333333s steps(1) infinite;transform-origin:5px -31px}
    .eye{animation:blink 3.6s linear infinite}.can{transform:rotate(-16deg)}
    .water,.watering{animation:outbound 28s steps(1) infinite}.harvest{animation:inbound 28s steps(1) infinite}

    .sickle{animation:cutStroke 1s steps(1) infinite}
    .swoosh{animation:slice 1s steps(1) infinite}
    .strain{animation:effort 28s steps(1) infinite}
    .restface{animation:normalFace 28s steps(1) infinite}
    .happy{animation:relief 28s steps(1) infinite}
    .pant{animation:effort 28s steps(1) infinite}
    .sweat{animation:drip .94s ease-in infinite}
    .stream{animation:fall .42s linear infinite}
    .glint{animation:glow 2.4s steps(4) infinite}.butterfly{animation:float 4s ease-in-out infinite}.wings{animation:flutter .32s steps(2) infinite}

    .sun{animation:sunpath 28s linear infinite}.moon{animation:moonpath 28s linear infinite}
    .night{animation:night 28s linear infinite}.dawn{animation:dawn 28s linear infinite}
    .spring{animation:spring 28s linear infinite}.summer{animation:summer 28s linear infinite}
    .autumn{animation:autumn 28s linear infinite}.winter{animation:winter 28s linear infinite}
    .treeleaf{animation:foliage 28s linear infinite}.hill{animation:hill 28s linear infinite}
    .far{animation:far 28s linear infinite}.road{animation:road 28s linear infinite}
    .flake{animation:snowfall 4s linear infinite}.petal{animation:floatdown 5s ease-in-out infinite}

    }
    @keyframes sunpath{0%{transform:translate(164px,112px)}10%{transform:translate(244px,60px)}22%{transform:translate(322px,36px)}34%{transform:translate(441px,28px)}45%{transform:translate(553px,30px)}56%{transform:translate(656px,50px)}68%{transform:translate(783px,104px)}73%{transform:translate(807px,156px)}74%,97%{transform:translate(130px,164px)}100%{transform:translate(164px,112px)}}
    @keyframes moonpath{0%,62%{transform:translate(185px,165px)}68%{transform:translate(217px,98px)}76%{transform:translate(270px,50px)}84%{transform:translate(358px,31px)}92%{transform:translate(574px,36px)}98%{transform:translate(680px,91px)}100%{transform:translate(710px,154px)}}
    @keyframes night{0%,100%{opacity:.48}8%,57%{opacity:0}72%,94%{opacity:1}}
    @keyframes dawn{0%,100%,60%{opacity:1}21%,42%,75%,91%{opacity:0}}
    @keyframes spring{0%,100%{opacity:.25}7%,19%{opacity:1}28%,97%{opacity:0}}
    @keyframes summer{0%,19%,54%,100%{opacity:0}28%,44%{opacity:1}}
    @keyframes autumn{0%,44%,78%,100%{opacity:0}52%,68%{opacity:1}}
    @keyframes winter{0%,67%,100%{opacity:0}78%,92%{opacity:1}}
    @keyframes foliage{0%,100%{fill:#64795e}12%{fill:#91b969}30%,42%{fill:#3c9654}55%{fill:#dd883e}68%{fill:#a4502e}80%,92%{fill:#375261}}
    @keyframes hill{0%,100%{fill:#557459}16%{fill:#9cbd60}37%{fill:#65a448}59%{fill:#c2823e}72%{fill:#554439}82%,91%{fill:#65889b}}
    @keyframes far{0%,100%{fill:#807d7d}18%,40%{fill:#70b4a1}56%{fill:#bb795c}74%,92%{fill:#32465c}}
    @keyframes road{0%,100%{fill:#b69e7c}20%,47%{fill:#e7c789}65%{fill:#c68d5c}81%,93%{fill:#bbcfd3}}
    @keyframes snowfall{0%{transform:translate(0,-16px)}50%{transform:translate(-18px,74px)}100%{transform:translate(6px,166px)}}
    @keyframes floatdown{0%{transform:translate(0,-15px) rotate(0deg)}50%{transform:translate(36px,79px) rotate(110deg)}100%{transform:translate(78px,172px) rotate(330deg)}}
    @keyframes slice{0%,50%,76%{opacity:0}56%{opacity:1}}
    </style>""")

    def cel(name, poses):
        return (
            "@keyframes "
            + name
            + "{"
            + "".join(
                f"{100 * i / len(poses):.3f}%{{transform:translate({x}px,{y}px) rotate({a}deg)}}"
                for i, (x, y, a) in enumerate(poses)
            )
            + "}"
        )

    add(
        "<style>"
        + cel(
            "weight",
            [
                (-1, 0, -1),
                (-1, 1, -1),
                (0, 1, 0),
                (1, 0, 1),
                (2, -2, 2),
                (1, -1, 1),
                (1, 0, 1),
                (1, 1, 1),
                (0, 1, 0),
                (-1, 0, -1),
                (-2, -2, -2),
                (-1, -1, -1),
            ],
        )
        + cel(
            "nod",
            [
                (0, 3, -4),
                (0, 6, -3),
                (-2, 5, -1),
                (-3, 1, 0),
                (-2, -4, 2),
                (0, -2, 2),
                (1, 1, 0),
                (1, 4, -2),
                (0, 5, -2),
                (-1, 2, -1),
                (-1, -3, 1),
                (0, -1, 1),
            ],
        )
        + cel(
            "tilt",
            [
                (0, 0, 0),
                (0, 0, 1),
                (0, 1, 3),
                (0, 0, 4),
                (0, 0, 4),
                (0, 0, 2),
                (0, 0, 0),
                (0, 0, -2),
                (0, 0, -3),
                (0, 0, -1),
            ],
        )
        + cel(
            "cutStroke",
            [
                (0, 0, 0),
                (0, 0, 3),
                (1, 0, 7),
                (2, 0, 12),
                (2, -1, 15),
                (3, -1, 16),
                (3, 0, 16),
                (1, 0, 12),
                (-2, 0, 3),
                (-4, 2, -5),
                (-2, 3, -6),
                (0, 2, -4),
                (0, 1, -2),
                (0, 0, -1),
            ],
        )
        + "</style>"
    )
    add("""<defs>
    <linearGradient id="day" x2="0" y2="1"><stop stop-color="#64c4df"/><stop offset="1" stop-color="#fff7c4"/></linearGradient>
    <linearGradient id="dusk" x2="0" y2="1"><stop stop-color="#ba8193"/><stop offset=".55" stop-color="#ffbd79"/><stop offset="1" stop-color="#fff4c2"/></linearGradient>
    <clipPath id="frame"><rect width="960" height="332" rx="18"/></clipPath>
    <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#142329"/><stop offset=".66" stop-color="#2e5753"/><stop offset="1" stop-color="#88a477"/></linearGradient>
    <linearGradient id="leaf" x2="0" y2="1"><stop stop-color="#d9f15e"/><stop offset=".38" stop-color="#d9f15e"/><stop offset=".68" stop-color="white"/></linearGradient>
    <g id="cloud" opacity=".35"><path d="M0 15Q6 9 20 10Q33-3 45 9Q59 6 67 13L95 15Z" fill="#bad5ad"/></g>
    <g id="tree" stroke-linecap="round"><path d="M-6-10Q-26-14-16-44Q-6-79 9-57Q32-10 6-10Z" class="treeleaf" fill="#365e45" stroke="#192f2b" stroke-width="2.5"/><path d="M-13-31Q-11-54-1-57" fill="none" stroke="#658955" stroke-width="4"/><path d="M0 0Q3-28-1-46M1-25L11-38M0-18L-9-30" fill="none" stroke="#192f2b" stroke-width="2.6"/></g>
    <path id="spark" d="M0-6 Q1 0 6 0Q0 1 0 6Q-1 0-6 0Q0-1 0-6" fill="#fff3aa"/>
    <g id="blade"><path d="M-2 0v-37h4v37z" fill="#654337"/><path d="M0-14v-27h10v27z" fill="#fff5ce" stroke="#825441" stroke-width="2"/><path d="M1-23h8M1-32h8" stroke="#c58c60" stroke-width="2"/></g>""")

    add("""<g id="seed"><ellipse cx="8" cy="10" rx="5.2" ry="3.6" transform="rotate(-20 8 10)" fill="#be7337" stroke="#5a3019" stroke-width="1.3"/><path d="M5 10Q6 7 10 8" stroke="#ffcd85" stroke-width="1.7" fill="none" stroke-linecap="round"/></g>
    <g id="sprout"><path d="M8 14Q9 5 1 5Q2 10 8 10Q8 3 15 3Q14 9 8 9" fill="#b3dc47" stroke="#75aa39" stroke-width=".95"/><path d="M8 14V9" stroke="#ebf9ac" stroke-width="1.5"/></g>
    <g id="bush"><path d="M8 14Q6 7 8 0M8 11L2 7M8 9L14 5" fill="none" stroke="#8aaf43" stroke-width="1.6"/><path d="M7 13Q0 13 0 8Q6 8 7 13M8 11Q10 6 16 7Q14 12 8 11M7 7Q1 6 1 1Q6 1 7 7M8 5Q8 0 15-1Q14 4 8 5" fill="#79ce54"/></g>
    <g id="berry"><path d="M0-3C5-6 6 3 0 5C-6 3-5-6 0-3" stroke="#831d22" fill="#ff473a" stroke-width=".85"/><path d="M0-2L-3-5L0-4L2-6L2-3L4-3Z" fill="#b2d940"/><circle cx="-1.4" cy="-.9" r="1.1" fill="#ffd2a5"/></g>""")
    add('<g id="fruit">' + use("bush", 0, 0) + use("berry", 8, 7, 1.38) + "</g>")
    symbols = (None, "seed", "sprout", "bush", "fruit")
    add('</defs><g clip-path="url(#frame)">')

    add(
        box(0, 0, 960, 170, "url(#day)")
        + '<g class="dawn" opacity="0">'
        + box(0, 0, 960, 170, "url(#dusk)")
        + '</g><g class="night">'
    )
    add(box(0, 0, 960, 168, "url(#sky)"))

    for _ in range(48):
        x, y = rng.randrange(960), rng.randrange(5, 99)
        add(
            at(
                x,
                y,
                f'<g class="glint" style="animation-delay:-{rng.random() * 3:.2f}s">{use("spark", 0, 0, rng.choice([0.18, 0.22, 0.42, 0.64]))}</g>',
            )
        )

    add(
        '</g><g class="sun"><circle r="36" fill="#fff2a1" opacity=".35"/><circle r="23" fill="#fff6af"/></g><g class="moon"><circle r="33" fill="#fff7bd" opacity=".12"/><path d="M3-22A23 23 0 1 0 21 10Q-8 10 3-22Z" fill="#fff0b5"/></g>'
    )
    for i, (x, y) in enumerate([(0, 26), (220, 52), (424, 12), (622, 42), (890, 18)]):
        add(
            f'<g transform="translate(-120 {y})"><g class="cloud" style="animation-delay:-{(x + 120) / 1100 * 80:.2f}s">{use("cloud", 0, 0, 1 if i % 2 else 1.32)}</g></g>'
        )

    add("""<path class="far" fill="#3c6357" d="M0 90Q80 42 182 96T392 85T554 87T769 90T960 77V158H0Z"/>
    <path fill="#24473f" d="M0 126Q137 65 272 113T562 103T775 115T960 100V163H0Z"/>
    <path class="hill" fill="#52724a" d="M0 127Q140 112 370 138T687 126T960 131V163H0Z"/>""")
    for x in [
        0,
        24,
        50,
        170,
        197,
        226,
        311,
        336,
        346,
        462,
        481,
        493,
        528,
        621,
        647,
        680,
        776,
        805,
        922,
        948,
        967,
    ]:
        z = rng.choice([0.62, 0.8, 1, 1.2])
        add(use("tree", x, 138, z))
        add(
            at(
                x,
                138,
                '<g class="spring" opacity="0"><path d="M-11-41q-12-13 0-15q10-21 20-5q15 4 6 15q-8 8-17 3Z" fill="#ffa5ba"/><circle cy="-55" r="4" fill="#ffe8d9"/><circle cx="9" cy="-48" r="3" fill="#fff4dc"/></g><path class="winter" opacity="0" d="M-16-42Q-7-82 11-56L16-39Q7-46 3-42L-4-48Z" fill="#e7f5fa"/>',
                z,
            )
        )
    add("""<g transform="translate(131 79) scale(.84)">
    <path d="M-15 0h30l10 75h-51Z" fill="#cfaa70" stroke="#182e28" stroke-width="3"/>
    <path d="M-14 0H4l4 75h-30Z" fill="#fae9bd"/>
    <path d="M-23 0L-8-19H8L23 0Z" fill="#d86040" stroke="#182e28" stroke-width="3"/>
    <path d="M-8 75V55q8-12 16 0v20M-4 22h9v13h-9Z" fill="#ffc766"/>
    <g class="mill"><use xlink:href="#blade"/><use xlink:href="#blade" transform="rotate(90)"/><use xlink:href="#blade" transform="rotate(180)"/><use xlink:href="#blade" transform="rotate(270)"/></g>
    <circle r="6" fill="#ffd466" stroke="#65382e" stroke-width="3"/></g>
    <g transform="translate(835 75)" stroke="#1b2e29" stroke-width="3" stroke-linejoin="round">
    <path d="M1 65V23L24 3H60L80 25V65Z" fill="#dc6541"/>
    <path d="M24 2h42l20 24H43Z" fill="#963e33"/><path d="M-6 26L23-2L49 26H39L23 10L5 26Z" fill="#ffedb3"/>
    <path d="M11 65V39H35V65" fill="#733730"/><path d="M12 41L34 63M34 41L12 63" stroke="#ffdda2"/>
    <path d="M52 35h16v14H52z" fill="#ffdd7b"/><path d="M60 35v14M52 42h16"/></g>""")

    add(
        '<g class="winter" opacity="0" fill="#ecf7fa"><path d="M827 101L857 70H904L924 102H877L858 83Z"/><path d="M78 63L92 43H111L125 64L110 59L93 60Z"/></g>'
    )
    add('<path fill="#385838" d="M0 133 Q130 155 303 138T641 135T960 133V190H0Z"/>')
    for x in range(0, 960, 17):
        y = rng.randrange(140, 151)
        add(
            at(
                x,
                y,
                '<path d="M0 10Q-2 0-8-5Q-1-4 1 2Q0-6 6-12L4 4Q8-1 12 0L8 10Z" fill="'
                + rng.choice(["#507842", "#679054", "#305244"])
                + '"/>',
            )
        )
        if rng.random() < 0.38:
            add(at(x, y - 4, '<circle r="2.4" fill="#f9c873"/>'))
    add(
        '<path d="M0 151Q80 146 289 151T628 149T960 150V176H0Z" class="road" fill="#bda270"/>'
    )

    for season, color, qty in [
        ("spring", "#ffc4d0", 26),
        ("autumn", "#ec8b2d", 28),
        ("winter", "#f2fbff", 82),
    ]:
        add(f'<g class="{season}" opacity="0">')
        for j in range(qty):
            snow = season == "winter"
            shape = (
                f'<circle r="{rng.choice([1.3, 1.9, 2.2])}" fill="{color}"/>'
                if snow
                else f'<path fill="{color}" d="M-5 0Q0-6 6 0Q1 5-5 0"/>'
            )
            add(
                at(
                    rng.randrange(-65, 985),
                    0,
                    f'<g class="{"flake" if snow else "petal"}" style="animation-delay:-{rng.random() * 5:.2f}s">{shape}</g>',
                )
            )
        add("</g>")
    for _ in range(74):
        add(
            box(
                rng.randrange(960),
                rng.randrange(154, 169),
                rng.randrange(3, 14),
                1.5,
                rng.choice(["#94784f", "#ead19a"]),
                1,
            )
        )
    add('<path fill="#172a24" d="M0 171Q222 165 402 170T764 170T960 169V332H0Z"/>')
    for j in range(7):
        y = 179 + j * 21
        add(box(10, y - 1, 940, 18, "#21352b", 9))
    # Match the water landing at +84 and the sickle tip at -84.
    # Each successive row lags by a small fraction of a second.
    speed = 1130 / 14
    schedule = []
    styles = []

    def pct(t):
        return f"{100 * t / 28:.4f}%"

    for col in range(53):
        center = 22 + col * 17.6
        water = (center + 85 - 84) / speed
        cut = 14 + (1045 - 84 - center) / speed

        styles.append(f"""@keyframes wet{col}{{
     0%,{pct(water - 0.01)}{{opacity:0}}{pct(water)}{{opacity:1}}
     {pct(water + 0.45)}{{opacity:.45}}{pct(cut)}{{opacity:.45}}{pct(cut + 0.27)},100%{{opacity:0}}}}
     @keyframes crop{col}{{

     0%,{pct(water)}{{transform:scale(0)}}{pct(water + 0.14)}{{transform:scale(1.08)}}
     {pct(water + 0.24)},{pct(cut)}{{transform:scale(1)}}
     {pct(cut + 0.12)}{{transform:translate(2px,-7px) rotate(16deg) scale(1.12)}}
     {pct(cut + 0.28)},100%{{transform:translate(9px,-18px) scale(0)}}}}
     @keyframes pop{col}{{0%,{pct(cut)}{{opacity:0}}{pct(cut + 0.09)}{{opacity:1}}{pct(cut + 0.35)},100%{{opacity:0}}}}
     @media(prefers-reduced-motion:no-preference){{
     .c{col} .wet{{animation:wet{col} 28s linear var(--lag) infinite both}}
     .c{col} .plant{{animation:crop{col} 28s linear var(--lag) infinite both}}
     .c{col} .pop{{animation:pop{col} 28s linear var(--lag) infinite both}}
     }}""")
        for row in range(7):
            n = col * 7 + row - offset
            if n < 0:
                continue
            if n >= len(days):
                break
            day, level = ordered[n]
            lag = row * 0.075
            x = center - 8
            y = 179 + row * 21
            add(
                f'<g class="c{col}" style="--lag:{lag:.3f}s" transform="translate({x:.1f} {y})"><title>{day} / {level}/4</title>'
            )

            add(box(0, 0, 15.5, 15, "#344337", 6) + box(4, 10, 8, 2, "#202e26", 1))
            add(
                '<g class="wet">'
                + box(0, 0, 16, 15, "#184b47", 6)
                + box(3, 3, 5, 2, "#79bfb3", 1)
                + "</g>"
            )
            if level:
                schedule.extend([(water + lag + 0.07, 1), (cut + lag + 0.20, -1)])

                add('<g class="plant">' + use(symbols[level], 0, 0))
                if level == 4:
                    add(
                        f'<g class="glint" style="animation-delay:-{n % 12 / 5}s">{use("spark", 14, 1, 0.8)}</g>'
                    )
                add(
                    '</g><g class="pop">'
                    + use("spark", 6, 1, 0.94)
                    + box(13, -5, 3, 3, "#ffce55")
                    + "</g>"
                )
            else:
                add(box(5, 7, 3, 2, "#706c49", 1))
            add("</g>")
    # Drive each digit from actual active cells, including interleaved rows.
    schedule.sort()
    active = sum(v > 0 for v in days.values())
    assert len(schedule) == 2 * active and all(0 < t < 28 for t, _ in schedule)
    add(
        '<g transform="translate(9 6) scale(.91)" class="tally">'
        + box(0, 0, 134, 32, "#244743", 9)
        + use("sprout", 6, 4, 1.5)
    )
    for k, base10 in enumerate([100, 10, 1]):
        changes = ["0%{transform:translateY(0px)}"]
        total = 0
        for t, delta in schedule:
            previous = total // base10 % 10
            total += delta
            assert 0 <= total <= active
            digit = total // base10 % 10
            if previous != digit:
                changes.append(
                    pct(t) + "{transform:translateY(-" + str(digit * 24) + "px)}"
                )
        assert total == 0
        changes.append("100%{transform:translateY(0px)}")
        styles.append("@keyframes digit" + str(k) + "{" + "".join(changes) + "}")
        styles.append(
            "@media(prefers-reduced-motion:no-preference){.tally{opacity:1}.d"
            + str(k)
            + "{animation:digit"
            + str(k)
            + " 28s steps(1) infinite}}"
        )
        add(
            f'<svg x="{36 + k * 12}" y="4" width="13" height="24" overflow="hidden"><g class="d{k}" font-family="monospace" font-size="19" font-weight="bold" fill="#fffce0">'
        )
        for digit in range(10):
            add(f'<text y="{digit * 24 + 19}">{digit}</text>')
        add("</g></svg>")
    add(
        f'<text x="76" y="22" fill="#b5dcaa" font-family="monospace" font-size="16">/ {active}</text></g>'
    )
    add("<style>" + "".join(styles) + "</style>")

    add('<g class="summer" opacity="0">')
    for x, y in [(235, 84), (619, 94), (806, 71), (365, 116)]:
        add(
            at(
                x,
                y,
                f'<g class="butterfly" style="animation-delay:-{x % 7}s"><g class="glint"><circle r="7" fill="#f8e981" opacity=".13"/><circle r="2" fill="#ffe887"/></g></g>',
            )
        )

    add("</g>")
    add("""<g transform="translate(361 163)"><g class="walk"><g class="turn">
    <ellipse cx="-7" cy="0" rx="45" ry="5" fill="#664222" opacity=".3"/>
    <g stroke="#181c17" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
    """)
    # Local duck coordinates face left. The carrier moves exactly one ground
    # increment per exposure, cancelled by the planted foot through toe-off.
    dx = 1130 / 252
    poses = [(-12 + dx * k, 0, 0) for k in range(6)] + [
        (14, -1.4, -5),
        (13, -3.2, -11),
        (8, -5, -12),
        (0, -5, 0),
        (-8, -3.5, 10),
        (-13, -1.5, 12),
    ]

    def web(k, near):
        x, y, a = poses[k]
        x += 1 if near else -1
        y += 1 if near else -1.6
        hip = 3 if near else -2
        color = "#ffb321" if near else "#ee8514"
        # Bend the ankle on the way forward, then open the web for landing.
        toe = (
            "M-2-5 Q-10-6 -16-1 Q-17 1 -14 1 Q-10 0 -8 2 Q-5 0 -2 2 Q3 2 4-1 L3-5"
            if k not in (7, 8, 9)
            else "M-2-5 Q-10-5 -13-1 Q-14 1 -11 1 Q-8 0 -6 1 Q-3 0 -1 1 Q3 1 4-1 L3-5"
        )
        # Shared silhouette: no seam or detached ankle between web and shin.
        return f'<g transform="translate({x:.3f} {y:.2f}) rotate({a})" stroke-width="2.15"><path fill="{color}" d="{toe} L{hip - x + 4:.2f} {-21 - y:.2f} l-8 0 Z"/><path d="M-8 1Q-7-1-5-2" stroke="#994610" stroke-width="1.1" fill="none"/></g>'

    for k in range(12):
        lo = k * 100 / 12
        hi = (k + 1) * 100 / 12
        start = "0%{opacity:0}" if k else ""
        add(
            f"<style>@media(prefers-reduced-motion:no-preference){{.feet{k}{{animation:f{k} .6666667s steps(1,end) infinite}}@keyframes f{k}{{{start}{lo:.6f}%{{opacity:1}}{hi:.6f}%{{opacity:0}}}}}}</style>"
        )
        add(
            f'<g class="feet{k}" opacity="{int(k == 0)}">'
            + web((k + 6) % 12, False)
            + web(k, True)
            + "</g>"
        )
    add("""<g class="body">
    <g transform="translate(-59 -126) scale(.247)" stroke-width="10">
    <path d="M315 120L393 87Q431 117 434 151L319 243Z" fill="#b1ce43"/>
    <path d="M149 381Q154 337 166 282Q174 245 126 61Q155 32 220 35L222 112Q236 56 257 15Q348 1 429 79C391 135 316 234 327 302L345 385Q374 371 381 354Q398 430 316 457Q257 482 182 452Q138 434 149 381Z" fill="url(#leaf)"/>
    <path d="M195 40L216 40L217 105L205 173Z" fill="#b5d342" stroke="none"/>
    <path d="M223 101Q205 165 204 236" fill="none"/>


    <g class="face">
    <g class="restface">
    <g transform="translate(0 288)"><g class="eye" fill="#111" stroke="none">
    <ellipse cx="187" cy="0" rx="12" ry="8" transform="rotate(-24 187 0)"/><ellipse cx="264" cy="0" rx="12" ry="8" transform="rotate(24 264 0)"/></g></g>
    <path d="M176 267l17 5M258 272l17-5" stroke-width="8"/>

    </g>
    <g class="strain" fill="none" stroke-width="10">
     <path d="M173 279l22 10-20 8M278 279l-21 10 20 8M214 265l-2 12M231 266v10"/>
     <path fill="#58d9ff" stroke="#204754" stroke-width="6" class="sweat" d="M305 207C295 229 262 255 294 267C331 276 320 234 305 207Z"/>
     <path class="sweat" style="animation-delay:-.5s" fill="#92e6ff" stroke="#204754" stroke-width="6" d="M348 204Q310 231 333 244Q359 250 348 204Z"/>
    </g>
    <g class="happy" fill="none" stroke-width="10"><path d="M170 292q14-23 28 0M251 292q14-23 28 0"/></g>
    <g fill="#ff98ba" stroke="none"><ellipse cx="157" cy="309" rx="15" ry="10"/><ellipse cx="295" cy="309" rx="15" ry="10"/></g>
    <g fill="#ffea70" stroke-width="8">
    <path d="M202 336C195 365 256 361 248 337Z"/>
    <path d="M263 342Q259 324 269 313C244 285 194 290 180 319C171 338 191 345 211 341L263 342Z"/>

    <path class="pant" fill="#b55346" stroke-width="6" d="M198 339Q217 373 249 341Z"/>
    <path d="M272 307Q251 333 273 354" fill="none"/></g></g>

    </g>
    <g class="harvest">
    <path fill="#ce873d" d="M15-29L46-29L41-6H21Z"/>

    <g fill="#f34e36" stroke-width="1.7"><circle cx="26" cy="-33" r="6"/><circle cx="38" cy="-32" r="6"/><circle cx="31" cy="-40" r="6"/></g>
    <path d="M20-17H43M17-24H45" stroke="#ffdb7a"/>

    <g transform="translate(8 -26)"><g class="sickle"><g transform="translate(-29 -6)">
    <path stroke="#513127" stroke-width="7" d="M4-5L-51 35"/>
    <path stroke="#da994e" stroke-width="3" d="M4-5L-51 35"/>
    <path transform="translate(0 -5)" fill="#e1f5ef" d="M-47 34Q-49 59-78 58Q-58 52-55 33Z"/>

    <path fill="white" d="M31 2Q18 1 4-6C-9-12-16 0-6 7Q8 17 25 15"/>
    <path d="M-81 48Q-74 43-66 34M-90 49L-82 44" fill="none" stroke="#fbf4bf" stroke-width="2" class="swoosh"/>
    </g></g></g></g>

    <g class="tilt">
    <g class="watering" transform="translate(-40 -25)"><g class="can">
    <path d="M-9-4Q-11-24 4-21Q16-20 12-6" stroke="#202824" stroke-width="7" fill="none"/>
    <path d="M-9-4Q-11-24 4-21Q16-20 12-6" stroke="#86e4dd" stroke-width="3" fill="none"/>
    <path d="M-13 11L-32-4L-29-9L-10-1Z" fill="#4eadae"/>
    <path d="M-36-2L-29-14L-26-8L-30-2Z" fill="#ffcc46"/>
    <path d="M-15-9H14V9Q12 14 5 14H-10Q-15 14-15 9Z" fill="#45b7b3"/>
    <path d="M-13-5H12" stroke="#a0f8e2"/>
    <path d="M-8 0V7" stroke="#8cead9"/></g></g>
    <path class="watering" fill="white" d="M9-34Q-3-35-13-41C-22-47-29-37-21-30Q-10-20 3-23"/>
    <g class="water" stroke="#43bbf4" fill="none"><path class="stream" stroke-width="3.6" stroke-dasharray="3 10" d="M-76-18Q-92-13-94 19M-73-16Q-82-8-84 23M-72-14Q-76-3-74 20"/>
    <path d="M-96 20l-4-4M-69 21l5-6" stroke="#d5ffff"/></g>

    </g>
    </g></g></g></g></g></g></svg>""")

    return "".join(out).replace("{active}", str(active))


if __name__ == "__main__":
    days = fetch()
    svg = render(days)
    ElementTree.fromstring(svg)
    TARGET.write_bytes(svg.encode())
    print(min(days), max(days), sum(v > 0 for v in days.values()), "active days")
