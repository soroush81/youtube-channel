"""Long video "Why You Feel Relieved When the Date Is Over" (people-who-prefer-being-single): 16:9 shots.

STAGE: STORYBOARD ONLY (owner, 2026-12-31: "اول استوری بردو‌که دراوردی بفرست اگه اوکی دادم بساز"). Each shot function draws one real
frame in the channel's established look (WARM CINEMATIC MODERN, rig v4, style.brand). The owner allowed a light polish
("میتونی سبک‌و بهترش کنیا ولی کلیاتش یکی باشه"): soft light pools, contact shadows and a foreground layer; characters, palette and pipeline
stay as they are. Movement for each shot is written in responses/storyboard_v1.md and is built only after the owner's OK.

Run:  python stories/single_life_anim.py board OUT_PREFIX [first last]
"""
from __future__ import annotations

import itertools
import math
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.character import _hand, _shade, _taper, character as rig  # noqa: E402
from modules.illustration_kit import svg_doc  # noqa: E402
from modules.style import CAST, P, brand, defs, picture, plant, shelf  # noqa: E402
from stories.adhd_short import txt  # noqa: E402
from stories.doing_nothing_short import crossed, hands, mug, phone_held, sky  # noqa: E402  (also adds the free "@" hand poses)

_ids = itertools.count(1)
ROOT = Path(__file__).resolve().parent.parent
W, H = 1920, 1080
INK = P["ink"]
LENA, JESS, MAN = CAST["lena"], CAST["jess"], CAST["stranger"]
AUNT = dict(shirt="#b5625a", skin="#e8b896", hair="#8a7a72", grey="#c9bdb4", hair_style="bob", pants="#5c4231", shoes="#2a2420")
GUEST = [dict(shirt="#d9a441", skin="#c68a5e", hair="#2b1d16", hair_style="short", pants="#3b4a63", shoes="#2a2420"),
         dict(shirt="#4f86a8", skin="#f0c7a4", hair="#7a4a2a", hair_style="long", pants="#4a3f45", shoes="#2a2420"),
         dict(shirt="#a8876a", skin="#8a5a3c", hair="#1f1611", hair_style="messy", pants="#3a3f4f", shoes="#2a2420")]
SOFT = dict(brow_in=3, brow_out=1, eye=.8, smile=.55, open=0)            # content, not grinning
SHUT = dict(brow_in=3, brow_out=0, eye=.05, smile=.45, open=0)           # eyes closed, breath out
POLITE = dict(brow_in=3, brow_out=2, eye=.9, smile=.75, open=0)          # the smile she wears for others
SMALL = dict(brow_in=6, brow_out=-1, eye=.85, smile=-.12, open=0)        # uneasy, kept in
HURT = dict(brow_in=7, brow_out=-3, eye=.85, smile=-.35, open=0)


# ------------------------------------------------------------------------------------------------ frame helpers
def R(x, y, w, h, c, r=0, o=1.0) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" opacity="{o}"/>'


def E(x, y, rx, ry, c, o=1.0) -> str:
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{o}"/>'


def glow(x, y, r, o=.6, c="gw") -> str:
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r}" fill="url(#{c})" opacity="{o}"/>'


def cam(b, k=1.0, cx=960, cy=540, dx=0, dy=0) -> str:
    return f'<g transform="translate({960 + dx},{540 + dy}) scale({k}) translate({-cx},{-cy})">{b}</g>'


def doc(b, mood=None, tint=None, to=.2) -> str:
    pre = ('<defs><radialGradient id="vg" cx=".5" cy=".46" r=".85"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".26"/></radialGradient>'
           '<radialGradient id="gw"><stop offset="0" stop-color="#ffe3a8" stop-opacity=".95"/><stop offset=".45" stop-color="#ffd48a" stop-opacity=".38"/><stop offset="1" stop-color="#ffd48a" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="gb"><stop offset="0" stop-color="#cfe6f4" stop-opacity=".9"/><stop offset="1" stop-color="#9fc4de" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="lamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff4dc" stop-opacity=".75"/><stop offset="1" stop-color="#fff4dc" stop-opacity="0"/></radialGradient>'
           '<filter id="lift" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="12" dy="8" stdDeviation="11" flood-color="#342b27" flood-opacity=".24"/></filter><filter id="blur"><feGaussianBlur stdDeviation="9"/></filter><filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#342b27" flood-opacity=".28"/></filter></defs>')
    t = f'<rect width="{W}" height="{H}" fill="{tint}" opacity="{to}" style="mix-blend-mode:multiply"/>' if tint else ""
    return brand(svg_doc(pre + defs() + b + t + f'<rect width="{W}" height="{H}" fill="url(#vg)"/>', W, H), mood)


def ch(p, x, y, s, e="calm", **kw) -> str:
    kw.setdefault("rest", "down")
    kw.setdefault("full", True)
    kw.setdefault("seed", f"{p['shirt']}{int(x)}")
    # soft shadow behind the figure: it lifts the characters off the set (polish, 2026-12-31)
    return f'<g filter="url(#lift)">{rig(p, x, y, s, kw.pop("t", .5), expr=e, **kw)}</g>'


def back(p, x, y, s, up=0.0) -> str:
    """A person seen from behind (foreground shoulders): same body, hair instead of a face."""
    hx, hy, k = x, y - 92 * s, s * 1.12
    h = E(hx, hy, 66 * k, 70 * k, p["hair"])
    if p["hair_style"] == "bun":
        h += E(hx + 3 * k, hy - 66 * k, 30 * k, 29 * k, p["hair"]) + f'<path d="M{hx - 14 * k},{hy - 74 * k} q14,-14 32,-2" stroke="{_shade(p["hair"], .2)}" stroke-width="{4 * k}" fill="none"/>'
    if p["hair_style"] == "curly":
        h += "".join(E(hx + 60 * k * math.cos(a), hy + 58 * k * math.sin(a), 24 * k, 24 * k, p["hair"]) for a in [i * math.pi / 6 for i in range(12)])
    c = p["shirt"]
    strands = "".join(f'<path d="M{hx + d * k},{hy - 60 * k} Q{hx + 1.5 * d * k},{hy - 10 * k} {hx + d * k},{hy + 48 * k}" stroke="{_shade(p["hair"], .12)}" stroke-width="{4 * k}" fill="none" opacity=".6"/>' for d in (-32, -10, 14, 36)) if p["hair_style"] != "curly" else ""
    h += strands
    return (legs_back(p, x, y, s) + R(x - 17 * s, y - 50 * s, 34 * s, 60 * s, _shade(p["skin"], -.08), 8) + _taper((x - 88 * s, y + 40 * s), (x - 112 * s, y + 250 * s), 58 * s, 46 * s, _shade(c, -.1)) + _taper((x + 88 * s, y + 40 * s), (x + 112 * s, y + 250 * s), 58 * s, 46 * s, _shade(c, -.1))
            + f'<path d="M{x - 106 * s},{y + 44 * s} C{x - 104 * s},{y} {x - 60 * s},{y - 8 * s} {x - 34 * s},{y - 10 * s} H{x + 34 * s} C{x + 60 * s},{y - 8 * s} {x + 104 * s},{y} {x + 106 * s},{y + 44 * s} L{x + 90 * s},{y + 326 * s} H{x - 90 * s} Z" fill="{c}"/>'
            f'<path d="M{x - 30 * s},{y - 8 * s} Q{x},{y + 8 * s} {x + 30 * s},{y - 8 * s}" stroke="{_shade(c, -.14)}" stroke-width="{9 * s}" fill="none"/>' + h)


def legs_back(p, x, y, s) -> str:
    c = p["pants"]
    return E(x, y + 768 * s, 150 * s, 20 * s, INK, .16) + "".join(_taper((x + d * 46 * s, y + 320 * s), (x + d * 54 * s, y + 730 * s), 84 * s, 58 * s, c) + R(x + d * 54 * s - 36 * s, y + 726 * s, 72 * s, 34 * s, p["shoes"], 14 * s) for d in (-1, 1))


def bubble(x, y, s, mine=False, size=46, w=None) -> str:
    lines = s.split("|")
    w = w or max(len(q) for q in lines) * size * .54 + 70
    h = len(lines) * size * 1.25 + 44
    return R(x, y, w, h, "#8271b5" if mine else "#eadbc4", 34) + "".join(txt(x + 36, y + 22 + size * (1.0 + 1.25 * i), q, size, "#ffffff" if mine else INK, 800, "start") for i, q in enumerate(lines))


def handset(inner, x=640, y=70, w=600, h=1120, bg="#fffaf3", hand=True, thumb=(840, 900), sk=None) -> str:
    sk = sk or LENA["skin"]
    o = (_taper((x + 330, 1500), (x + 320, 1130), 380, 290, LENA["shirt"]) + f'<path d="M{x - 10},1140 C{x - 60},960 {x - 40},820 {x + 40},720 H{x + w} C{x + w + 40},880 {x + w + 20},1050 {x + w - 50},1180 Z" fill="{sk}"/>') if hand else ""
    o += f'<g filter="url(#sh)">{R(x, y, w, h, "#2a2f3a", 66)}</g><clipPath id="hs">{R(x + 20, y + 20, w - 40, h - 40, "#fff", 50)}</clipPath><g clip-path="url(#hs)">{R(x + 20, y + 20, w - 40, h - 40, bg)}{inner}</g>' + R(x + w / 2 - 62, y + 34, 124, 24, "#2a2f3a", 12)
    if hand:
        o += "".join(R(x + w - 26, 640 + 92 * i, 58, 76, _shade(sk, -.04), 30) for i in range(4))
        if thumb:
            o += _taper((x + 10, 1190), thumb, 130, 74, sk) + E(thumb[0] + 5, thumb[1] - 10, 19, 23, _shade(sk, .3), .8)
    return o


def head_row(name, col, x=640, y=70, w=600) -> str:
    return R(x + 20, y + 20, w - 40, 120, "#f1e5d3") + E(x + 88, y + 92, 28, 28, col) + txt(x + 134, y + 106, name, 42, INK, 900, "start")


# ------------------------------------------------------------------------------------------------ Lena's flat: one place, always the same
def city_window(x, y, w, h, eve=0.0, night=False) -> str:
    o = R(x - 18, y - 18, w + 36, h + 36, P["wood"], 10)
    if not night:
        q = sky(x, y, w, h, 1.2, eve)
        for i in set(re.findall(r'id="([^"]+)"', q)):       # several windows can stand in one frame: ids must differ
            n = f"{i}w{next(_ids)}"
            q = q.replace(f'id="{i}"', f'id="{n}"').replace(f"url(#{i})", f"url(#{n})")
        o += q
    if night:
        o += R(x, y, w, h, "#263a57") + R(x, y + h * .5, w, h * .5, "#34507a", 0, .6) + "".join(R(x + a * w, y + b * h, c * w, (1 - b) * h, k) for a, b, c, k in ((0, .7, .27, "#1b2536"), (.25, .57, .24, "#222f45"), (.49, .74, .22, "#1b2536"), (.7, .66, .3, "#212d42")))
        o += "".join(E(x + a * w, y + b * h, 2.5, 2.5, "#f4ead8", .8) for a, b in ((.12, .16), (.3, .3), (.42, .12), (.6, .34), (.9, .4))) + glow(x + w * .76, y + h * .22, min(w, h) * .2, .35, "gb") + E(x + w * .76, y + h * .22, 26, 26, "#f4ead8") + "".join(R(x + a * w, y + b * h, 17, 24, "#ffd98f", 2) for a, b in ((.08, .74), (.2, .82), (.36, .62), (.44, .75), (.62, .8), (.7, .88), (.86, .8), (.3, .9)))
    return o + R(x + w / 2 - 7, y, 14, h, P["wood"]) + R(x, y + h * .46, w, 13, P["wood"]) + R(x - 34, y + h + 12, w + 68, 24, P["wood_dark"], 7)


def curtains(x, y, w, h, c="#f0d9b8") -> str:
    o = R(x - 90, y - 48, w + 180, 12, P["wood_dark"], 6)
    for a in (x - 74, x + w - 6):
        o += f'<path d="M{a},{y - 38} H{a + 80} Q{a + 86},{y + h * .5} {a + 84},{y + h + 90} H{a - 4} Q{a - 2},{y + h * .5} {a},{y - 38} Z" fill="{c}"/>' + "".join(f'<path d="M{a + 80 * k},{y - 38} V{y + h + 90}" stroke="{_shade(c, -.1)}" stroke-width="5"/>' for k in (.3, .62))
    return o


def floor_lamp(x, y, on=True) -> str:
    return (glow(x, y - 480, 420, .75) if on else "") + E(x, y, 62, 12, P["wood_dark"]) + R(x - 5, y - 440, 10, 440, P["wood_dark"]) + f'<path d="M{x - 82},{y - 400} L{x - 48},{y - 530} H{x + 48} L{x + 82},{y - 400} Z" fill="{"#ffe2a0" if on else "#e3cfae"}"/>'


def couch(x=960, y=560, w=900) -> str:
    c, a = "#9db4a0", x - w / 2
    d = _shade(c, -.1)
    return (E(x, y + 372, w * .54, 26, INK, .16) + R(a + 30, y, w - 60, 330, c, 62) + R(x - 3, y + 16, 6, 190, d) + R(a + 60, y + 190, w - 120, 104, _shade(c, .1), 34) + R(a + 30, y + 278, w - 60, 78, d, 22)
            + "".join(R(q, y + 118, 104, 236, "#92aa96", 46) + R(q + 14, y + 130, 76, 42, _shade("#92aa96", .12), 21) for q in (a, a + w - 104)) + f'<g transform="rotate(-10 {a + 190} {y + 140})">{R(a + 126, y + 84, 126, 116, "#e6b75a", 28)}</g>')


def walls(night=False, floor=820) -> str:
    o = R(-300, -300, 2520, 1500, "url(#st_wall)") + R(-300, floor - 170, 2520, 170, P["wainscot"]) + R(-300, floor - 176, 2520, 12, P["trim"]) + R(-300, floor, 2520, 700, "url(#st_floor)")
    return o + "".join(f'<path d="M{x},{floor} L{x + (x - 960) * .22},1160" stroke="{P["floor_line"]}" stroke-width="3" opacity=".5"/>' for x in range(-100, 2200, 210))


def living(eve=0.0, night=False, lamp=False, floor=820) -> str:
    o = walls(night, floor) + city_window(190, 130, 460, 430, eve, night) + curtains(190, 130, 460, 430)
    if not night:
        o += f'<path d="M650,560 L980,{floor + 260} L380,{floor + 260} L200,560 Z" fill="#ffe7b0" opacity=".20"/>'
    o += E(960, floor + 92, 720, 74, "#c9a27e") + f'<ellipse cx="960" cy="{floor + 92}" rx="684" ry="60" fill="none" stroke="#f5ebdd" stroke-width="5" opacity=".6"/>'
    return o + picture(830, 170, 300, 210, "#8ba987") + shelf(1230, 330, 360) + floor_lamp(1660, floor + 40, lamp) + plant(120, floor + 40, 1, 1.7) + side_table(1500, floor + 30) + picture(1270, 40, 150, 130, "#83b5d2") + picture(1450, 24, 120, 160, "#c96f65")


def side_table(x, y) -> str:
    return E(x, y + 6, 90, 12, INK, .15) + R(x - 74, y - 150, 148, 16, P["wood_top"], 8) + "".join(R(q, y - 136, 10, 140, P["wood_dark"]) for q in (x - 58, x + 48)) + R(x - 50, y - 166, 92, 16, "#c96f65", 3) + R(x - 42, y - 180, 80, 14, "#4f86a8", 3) + f'<path d="M{x + 2},{y - 216} h34 l-4,36 h-26 Z" fill="#fffaf3"/>'


def door(x, floor, open_=0.0, h=620, w=330) -> str:
    """The front door: the video's motif. open_ 0..1 swings toward us."""
    y, c = floor - h, "#4f86a8"
    o = R(x - 26, y - 26, w + 52, h + 26, P["wood"], 6)
    if open_:
        o += R(x, y, w, h, "#d9b98c") + glow(x + w / 2, y + 150, 260, .8)
        k = w * (1 - .62 * open_)
        return o + f'<path d="M{x},{y} L{x + k},{y + 26 * open_} V{floor + 30 * open_} L{x},{floor} Z" fill="{_shade(c, -.06)}"/>' + E(x + k - 26, y + h * .54, 11, 13, "#e6b75a")
    return o + R(x, y, w, h, c, 4) + "".join(R(x + 40, y + a, w - 80, b, _shade(c, -.1), 8) + R(x + 48, y + a + 8, w - 96, b - 16, _shade(c, .05), 6) for a, b in ((50, 210), (330, 220))) + E(x + w - 36, y + h * .5, 14, 14, "#e6b75a") + E(x + w / 2, y + 160, 9, 9, "#e6b75a")


def hall(warm=True, open_=0.0, coat=True, floor=880) -> str:
    """Hallway behind the front door; the living room and its lamp are visible on the right."""
    o = walls(floor=floor) + door(330, floor, open_)
    o += R(780, 300, 250, 16, P["wood_dark"], 6) + "".join(R(806 + 66 * i, 312, 12, 34, "#e6b75a", 6) for i in range(4))
    if coat:
        o += f'<path d="M812,336 q-54,30 -58,120 l-8,220 h140 l-8,-220 q-6,-90 -52,-120 Z" fill="#a8876a"/><path d="M816,350 V676" stroke="{_shade("#a8876a", -.16)}" stroke-width="5"/>'
    o += E(500, floor + 60, 250, 28, "#c9a27e") + R(770, floor - 26, 270, 26, P["wood"], 6)
    # opening to the living room
    o += R(1150, 90, 720, floor - 90, P["trim"]) + f'<clipPath id="op">{R(1176, 116, 668, floor - 116, "#fff")}</clipPath><g clip-path="url(#op)"><g transform="translate(1000,{floor - 700}) scale(.78)">{living(1, warm, warm, 820)}{couch(700, 520, 800)}</g></g>'
    if warm:
        o += f'<path d="M1176,{floor} L1844,{floor} L1500,1160 L700,1160 Z" fill="#ffd48a" opacity=".22"/>' + glow(1480, 520, 620, .5)
    return o


def kitchen(night=True, light=1.0, floor=850) -> str:
    c = "#8ba987"
    o = walls(floor=floor) + "".join(R(560 + a * 118, 380 + b * 62, 112, 56, ("#f3e6d2", "#efdfc6")[(a + b) % 2], 5) for a in range(12) for b in range(4))
    o += R(300, 640, 1700, 30, "#c9a27e", 6) + R(300, 670, 1700, floor - 670, _shade(c, -.04)) + "".join(R(330 + i * 235, 694, 205, floor - 722, _shade(c, .08), 8) + R(400 + i * 235, 712, 64, 10, "#e6b75a", 5) for i in range(7))
    o += city_window(690, 130, 380, 290, 0, night) + R(1190, 120, 640, 200, _shade(c, .05), 10) + "".join(R(1206 + i * 208, 136, 194, 168, _shade(c, .13), 8) for i in range(3))
    o += R(20, 220, 270, floor - 212, "#dfe7e4", 24) + R(20, 470, 270, 8, "#b8c7c3") + R(250, 330, 14, 90, "#9fb0ac", 7) + R(250, 520, 14, 120, "#9fb0ac", 7)
    o += f'<path d="M1440,632 v-90 q0,-54 54,-54 q50,0 50,44" stroke="#9fb0ac" stroke-width="18" fill="none"/>' + R(1330, 626, 270, 18, "#dfe7e4", 6) + plant(1120, 640, 1, .75) + mug(1720, 632, 1, 0, .7)
    o += R(330, 470, 210, 10, P["wood_dark"], 5) + "".join(R(350 + 50 * i, 480, 7, 52 + 10 * (i % 2), "#9fb0ac", 3) + E(353 + 50 * i, 546 + 10 * (i % 2), 14, 18, ("#96745a", "#9fb0ac")[i % 2]) for i in range(4))
    o += "".join(R(350 + 62 * i, 572 - 10 * i, 50, 68 + 10 * i, c, 8) + R(354 + 62 * i, 562 - 10 * i, 42, 13, P["wood"], 4) for i, c in enumerate(("#e6b75a", "#f3e6d2", "#c96f65")))
    o += R(1290, 690, 78, 118, "#fffaf3", 6) + R(1290, 772, 78, 10, "#c96f65") + "".join(E(1470 + 38 * i, 60 - 0 * i, 0, 0, "#fff") for i in range(1)) + f'<path d="M300,676 H2000" stroke="{INK}" stroke-width="10" opacity=".10"/>'
    return o + (glow(1000, 60, 760, .5 * light) if light else "")


# ------------------------------------------------------------------------------------------------ gallery
BLUE = "#3f7fae"


def blue_painting(x, y, w, h, frame=True, gap=True) -> str:
    """Jess's big painting: water at night. The lower right corner is the one Lena kept calling not done."""
    o = R(x - 16, y - 16, w + 32, h + 32, "#fffaf3", 4) if frame else ""
    cid = f"bp{int(x)}{int(w)}"
    o += f'<clipPath id="{cid}">{R(x, y, w, h, "#fff")}</clipPath><g clip-path="url(#{cid})">' + R(x, y, w, h, BLUE)
    for i, c in enumerate(("#5b9bc4", "#2f6690", "#7fb3cc", "#285a80", "#4f8fb0")):
        yy = y + h * (.18 + .17 * i)
        o += f'<path d="M{x - 20},{yy} C{x + w * .25},{yy - h * .13} {x + w * .45},{yy + h * .12} {x + w * .7},{yy - h * .02} S{x + w},{yy + h * .05} {x + w + 20},{yy - h * .04} V{yy + h * .11} C{x + w * .8},{yy + h * .16} {x + w * .5},{yy + h * .02} {x + w * .3},{yy + h * .13} S{x},{yy + h * .06} {x - 20},{yy + h * .13} Z" fill="{c}" opacity=".9"/>'
    o += E(x + w * .3, y + h * .2, h * .075, h * .075, "#f6e3b8") + "".join(R(x + w * (.24 + .02 * (i % 3)), y + h * (.36 + .1 * i), w * .12, h * .016, "#f6e3b8", 4, .7) for i in range(5))
    if gap:
        o += f'<path d="M{x + w * .82},{y + h} Q{x + w * .86},{y + h * .86} {x + w},{y + h * .8} V{y + h} Z" fill="#8fb9cf"/>' + "".join(f'<path d="M{x + w * (.87 + .035 * i)},{y + h * .985} l{w * .03},-{h * (.05 + .02 * i)}" stroke="#d6e6ee" stroke-width="{max(2, h * .012)}" stroke-linecap="round"/>' for i in range(3))
    return o + "</g>"


def small_art(x, y, w, h, c, k) -> str:
    return R(x - 10, y - 10, w + 20, h + 20, "#fffaf3", 3) + R(x, y, w, h, c) + (E(x + w * .5, y + h * .55, w * .26, h * .24, _shade(c, .25)) if k % 2 else f'<path d="M{x},{y + h * .7} Q{x + w * .4},{y + h * .3} {x + w},{y + h * .62} V{y + h} H{x} Z" fill="{_shade(c, -.2)}"/>')


def gallery(big=True, floor=840, day=False, left=True) -> str:
    o = R(-300, -300, 2520, 1500, "#efe6da") + R(-300, floor, 2520, 700, "#c9ae90") + R(-300, floor - 16, 2520, 16, "#d9c9b4") + "".join(f'<path d="M{x},{floor} L{x + (x - 960) * .3},1160" stroke="#b3977a" stroke-width="3" opacity=".5"/>' for x in range(-100, 2200, 260))
    o += R(-300, 40, 2520, 12, "#5c4231") + "".join(R(q - 14, 52, 28, 40, "#342b27", 6) + f'<path d="M{q - 12},92 L{q - 190},{floor - 120} H{q + 190} L{q + 12},92 Z" fill="#fff4dc" opacity=".26"/>' for q in (330, 960, 1560))
    if big:
        o += blue_painting(700, 190, 520, 380)
    for i, (x, y, w, h, c) in enumerate(((90, 240, 190, 240, "#e6b75a"), (350, 290, 210, 160, "#c96f65"), (1330, 230, 170, 230, "#8ba987"), (1560, 300, 190, 150, "#d9a441"), (1810, 230, 180, 240, "#8271b5"))):
        if i < 2 and not left:
            continue
        o += small_art(x, y, w, h, c, i)
    o += "".join(R(x, 520, 46, 26, "#fffaf3", 2) + R(x + 7, 528, 32, 4, "#a39486") + R(x + 7, 536, 22, 4, "#a39486") for x in (296, 584, 1520, 1766))
    o += "".join(E(q, floor + 90, 210, 26, "#fff4dc", .4) for q in (330, 960, 1560))
    if day:
        o += '<path d="M1500,-20 L1920,-20 V620 L1180,1080 H700 Z" fill="#fff1c4" opacity=".28"/>'
    return o


def cup(x, y, s=1.0) -> str:
    return f'<path d="M{x - 22 * s},{y - 54 * s} H{x + 22 * s} L{x + 16 * s},{y} H{x - 16 * s} Z" fill="#fffaf3" stroke="#cdb69d" stroke-width="{3 * s}"/>'


def with_cup(h, s):
    return cup(h[1][0] + 2 * s, h[1][1] + 16 * s, 1.25 * s)


def with_phone(h, s):
    return phone_held(h[1][0] - 30 * s, h[1][1] - 126 * s, s, .8)


def ear(sk):
    def f(h, s):
        x, y = h[1]
        return f'<g transform="rotate(10 {x} {y})">{R(x - 20 * s, y - 60 * s, 34 * s, 112 * s, "#2a2f3a", 10 * s)}</g>'
    return f


def drinks(x, floor) -> str:
    return R(x, floor - 190, 330, 22, "#fffaf3", 5) + f'<path d="M{x + 8},{floor - 168} H{x + 322} L{x + 306},{floor + 40} H{x + 24} Z" fill="#efe1cc"/>' + "".join(cup(x + 50 + i * 46, floor - 190, .8) for i in range(4)) + R(x + 250, floor - 280, 34, 92, "#6b8f71", 8) + R(x + 259, floor - 312, 16, 36, "#6b8f71", 5)


# ------------------------------------------------------------------------------------------------ shots
def s_date():
    o = R(-50, -50, 2020, 1180, "#7a4d40") + R(-50, 760, 2020, 400, "#5a3b34") + R(1330, 110, 430, 380, "#4a3128", 8) + city_window(1350, 130, 390, 340, 0, True)
    o += "".join(E(80 + k * 150, 88 + 24 * math.sin(k), 11, 11, "#ffd58a") + glow(80 + k * 150, 88 + 24 * math.sin(k), 90, .5) for k in range(13)) + picture(170, 180, 260, 190, "#c96f65")
    o += ch(LENA, 700, 520, 1.0, "laugh", full=False, look=.75, tilt=5, pose=hands(-60, 190, 66, 150)) + ch(MAN, 1220, 520, 1.0, "happy", full=False, look=-.75, tilt=-4, pose=hands(-150, 70, 60, 190))
    o += R(330, 726, 1260, 34, "#96745a", 12) + R(370, 760, 1180, 330, "#765640") + E(960, 730, 50, 8, INK, .3) + R(940, 640, 40, 86, "#fffaf3", 8) + E(960, 622, 10, 20, "#ffcf5c") + glow(960, 620, 300, .85)
    for x in (560, 1370):
        o += E(x, 724, 110, 14, "#fffaf3") + E(x, 720, 70, 8, "#e9d7bf")
    return doc(o, "relationships")


def street_night(shift=0) -> str:
    o = R(-50, -50, 2020, 900, "#33435c") + E(1560, 150, 44, 44, "#f4ead8")
    for i, c in enumerate(("#6d5a63", "#54647c", "#7a5c54", "#5d6b70", "#6a5a72")):
        x = -60 + i * 410 - shift
        o += R(x, 160 + 50 * (i % 3), 400, 760, c) + "".join(R(x + 50 + a * 116, 230 + 50 * (i % 3) + b * 130, 66, 84, "#ffd98f" if (a + b + i) % 3 else "#3f4c60", 6) for a in range(3) for b in range(4))
    return o + R(-50, 850, 2020, 300, "#8a7d70") + R(-50, 846, 2020, 14, "#a39486") + "".join(R(q, 330, 12, 520, "#2a2f3a") + glow(q + 6, 320, 330, .8) + E(q + 6, 322, 26, 22, "#ffe2a0") for q in (420, 1510))


def s_bye():
    o = street_night() + ch(MAN, 500, 440, .56, "happy", pose="wave", look=.4) + ch(LENA, 1180, 330, .86, SOFT, walk=True, t=1.18, look=.25, lean=2)
    return doc(o)


def s_enter():
    o = hall(True, 1.0, coat=False) + ch(LENA, 640, 330, .76, "tired", look=.5, pose=hands(-150, 120, 100, 280), walk=True, t=1.2)
    return doc(o)


def shoulders(e=SHUT, k=1.55, warm=True, coat=True, one_shoe=True) -> str:
    """SIGNATURE FRAME A: back against the closed front door, shoulders come down."""
    o = hall(warm, 0, coat) + ch(LENA, 500, 372, .70, e, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292))
    if one_shoe:
        o += R(640, 900, 62, 26, "#2a2420", 12)
    return doc(cam(o, k, 640, 470), "happiness")


def s_shoulders1():
    return shoulders()


def s_mirror():
    o = walls(floor=1000) + R(520, 40, 880, 930, P["wood"], 26) + R(548, 68, 824, 874, "#dbe6e8", 14) + f'<clipPath id="mr">{R(548, 68, 824, 874, "#fff", 14)}</clipPath><g clip-path="url(#mr)">{R(548, 68, 824, 874, "#ead9c2")}{R(1130, 160, 180, 800, "#4f86a8", 6)}{glow(760, 170, 460, .7)}'
    o += ch(LENA, 930, 520, 1.5, dict(brow_in=1, brow_out=-1, eye=.7, smile=.25, open=0), full=False, tilt=3, pose=hands(-108, 250, 62, -40)) + '<path d="M600,68 L760,68 L560,560 L548,560 V260 Z" fill="#ffffff" opacity=".25"/></g>'
    o += R(430, 960, 1060, 40, P["wood"], 8) + E(700, 954, 60, 12, "#e6b75a") + plant(1420, 960, 1, 1.1)
    return doc(o)


def s_dooralone():
    o = hall(False, 0, True) + R(-300, -300, 2520, 1700, "#243a43", 0, .52) + R(330, 872, 330, 12, "#ffe2a0") + glow(495, 890, 420, .8) + R(700, 900, 62, 26, "#2a2420", 12)
    return doc(cam(o, 1.5, 620, 600))


def sit_couch(e, x=960, extra="", eve=1.0, night=True, lamp=True, k=1.0, cx=960, cy=600, wig=0, **kw) -> str:
    o = living(eve, night, lamp) + couch(960, 540) + ch(LENA, x, 545, .62, e, full=False, **kw) + crossed(x, 545 + 302 * .62, .62, wig) + extra
    return cam(o, k, cx, cy)


def s_couch():
    return doc(sit_couch(SOFT, k=1.45, cx=1000, cy=600, look=-.3, tilt=7, pose=hands(-30, 150, 40, 170), held=lambda h, s: R(h[0][0] - 50, h[0][1] - 40, 150, 130, "#e6b75a", 30)), "happiness")


def kitchen_shoulders(e=SHUT, k=1.55, lit=0.0, **kw) -> str:
    """SIGNATURE FRAME B: the same pose, same size, same place in frame, but in the kitchen."""
    o = kitchen(True, .45) + ch(LENA, 500, 372, .70, e, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292), **kw)
    return cam(o + R(620, 628, 74, 14, "#2a2f3a", 6) + (glow(656, 628, 190, lit, "gb") if lit else ""), k, 640, 470)


def s_tease():
    return doc(kitchen_shoulders(lit=.9), None, "#b9c9dc", .55)


def s_morning():
    o = living(.0) + couch(1130, 540, 760) + ch(LENA, 345, 372, .74, SOFT, look=-.6, tilt=-5, gaze_y=.5, pose=hands(-190, 90, 108, 292), held=lambda h, s: f'<path d="M{h[0][0] - 70},{h[0][1] - 8} h64 v52 h-64 Z M{h[0][0] - 70},{h[0][1] + 6} l-46,-34" fill="#c96f65" stroke="#c96f65" stroke-width="10"/>') + plant(120, 860, 1, 1.7)
    return doc(o, "happiness")


def s_calendar():
    o = R(-50, -50, 2020, 1180, "#dfe7e4") + f'<g filter="url(#sh)" transform="rotate(-1.5 960 540)">{R(420, 90, 1080, 800, "#fffaf3", 14)}{R(420, 90, 1080, 120, "#c96f65", 14)}</g>' + txt(960, 172, "MAY", 72, "#ffffff")
    for a in range(7):
        o += txt(500 + a * 153, 262, "MTWTFSS"[a], 40, INK)
        for b in range(4):
            wk = a > 4
            o += R(436 + a * 153, 286 + b * 144, 138, 130, "#fdeec9" if wk else "#f5ebdd", 10)
    ic = {(5, 0): '<path d="M0,20 q20,-24 40,0 t40,0" stroke="#4f86a8" stroke-width="9" fill="none"/>', (6, 0): R(8, 0, 64, 40, "#8271b5", 8), (5, 1): '<path d="M8,34 h64 l-8,-26 h-48 Z" fill="#c96f65"/>', (6, 1): E(40, 18, 30, 30, "#e6b75a"),
          (5, 2): R(4, 2, 72, 44, "#2a2f3a", 6), (6, 2): '<path d="M4,30 h72 M10,14 h60" stroke="#8ba987" stroke-width="12" stroke-linecap="round"/>', (5, 3): '<path d="M10,40 L40,-6 L70,40 Z" fill="#8ba987"/>', (6, 3): E(40, 18, 34, 22, "#83b5d2"), (3, 1): '<path d="M40,40 l-26,-26 a16,16 0 0 1 26,-18 a16,16 0 0 1 26,18 Z" fill="#c96f65"/>'}
    for (a, b), g in ic.items():
        o += f'<g transform="translate({466 + a * 153},{334 + b * 144})">{g}</g>'
    o += _taper((1880, 1180), (1500, 900), 170, 120, LENA["shirt"]) + _hand(1420, 836, 4.4, LENA["skin"], 118, 1) + f'<g transform="translate(1394,800) rotate(-40)">{R(-9, -10, 18, 170, "#e6b75a", 6)}</g>'
    return doc(o)


def s_bed():
    o = R(-50, -50, 2020, 1180, "#a27a57") + "".join(f'<path d="M{x},-50 V1130" stroke="#8d6847" stroke-width="4"/>' for x in range(60, 1920, 190)) + E(960, 560, 800, 520, "#c9a27e")
    o += f'<g filter="url(#sh)">{R(480, 40, 960, 1000, "#765640", 30)}{R(506, 70, 908, 944, "#fffaf3", 26)}</g>' + R(540, 100, 390, 180, "#e9e2f2", 60) + R(990, 100, 390, 180, "#e9e2f2", 60)
    g = _taper((40, 250), (120, 560), 92, 70, LENA["pants"]) + _taper((-40, 250), (-140, 540), 92, 70, _shade(LENA["pants"], .1)) 
    g += ch(LENA, 0, 0, 1.0, dict(brow_in=2, brow_out=0, eye=0.02, smile=.5, open=.12), full=False, tilt=10, pose=hands(-320, -30, 300, 130))
    o += f'<g transform="translate(930,410) rotate(-38) scale(.95)">{g}</g>'
    o += '<path d="M506,700 C720,560 900,760 1130,690 S1360,800 1414,720 V990 Q1414,1014 1390,1014 H530 Q506,1014 506,990 Z" fill="#83b5d2"/><path d="M506,700 C720,560 900,760 1130,690 S1360,800 1414,720" stroke="#cfe2ee" stroke-width="26" fill="none"/><path d="M620,820 q120,-50 240,10 M960,880 q140,-60 300,0" stroke="#5f93b3" stroke-width="8" fill="none" opacity=".6"/>'
    return doc(o + '<path d="M1500,-50 H1970 V700 L1200,1130 H700 Z" fill="#fff1c4" opacity=".16"/>')


def bowl(h, s):
    x, y = h[0][0] + 14 * s, h[0][1] + 4 * s
    return f'<path d="M{x - 62 * s},{y - 34 * s} H{x + 62 * s} Q{x + 56 * s},{y + 32 * s} {x},{y + 32 * s} Q{x - 56 * s},{y + 32 * s} {x - 62 * s},{y - 34 * s} Z" fill="#83b5d2"/>' + E(x, y - 34 * s, 62 * s, 12 * s, "#fffaf3") + "".join(E(x + d * s, y - 36 * s, 9 * s, 5 * s, "#d9a441") for d in (-30, -8, 16, 36))


def s_cereal():
    o = kitchen(True, 1) + ch(LENA, 560, 350, .78, dict(brow_in=3, brow_out=3, eye=.7, smile=.6, open=.25), look=.3, lean=-3, pose=hands(-40, 150, 40, -34), held=lambda h, s: bowl(h, s) + f'<path d="M{h[1][0]},{h[1][1]} l{-34 * s},{-18 * s}" stroke="#9fb0ac" stroke-width="{9 * s}" stroke-linecap="round"/>') + R(820, 520, 100, 126, "#e6b75a", 6) + R(836, 556, 68, 50, "#c96f65", 6)
    return doc(cam(o, 1.12, 760, 500), "happiness")


def ocean(y=360) -> str:
    return R(-50, -50, 2020, 1180, "url(#st_sky)") + E(1460, 180, 60, 60, "#fff1c4") + glow(1460, 180, 330, .6) + R(-50, y, 2020, 900, "#5b9bc4") + "".join(f'<path d="M-50,{y + 50 + 60 * i} q60,-16 120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0" stroke="#8fc1da" stroke-width="{4 + i}" fill="none" opacity=".7"/>' for i in range(5))


def s_train():
    o = R(-50, -50, 2020, 1180, "#d9c3ab") + f'<clipPath id="tw">{R(560, 110, 1220, 560, "#fff", 60)}</clipPath>{R(534, 84, 1272, 612, "#765640", 80)}<g clip-path="url(#tw)">{ocean(390)}<path d="M500,640 Q900,560 1300,650 T1900,600 V760 H500 Z" fill="#8ba987"/></g>' + '<path d="M700,110 L900,110 L640,670 L560,670 V420 Z" fill="#fff" opacity=".18"/>'
    o += R(-50, 740, 2020, 400, "#a8876a") + R(120, 330, 480, 800, "#4f86a8", 70) + R(150, 360, 420, 300, "#5f93b3", 50) + ch(LENA, 640, 560, 1.12, SOFT, full=False, look=.85, tilt=6, gaze_y=-.15, pose=hands(-70, 210, 40, 215), light=1)
    o += _taper((560, 960), (930, 985), 150, 120, LENA['pants']) + _taper((700, 960), (1050, 1000), 150, 120, _shade(LENA['pants'], .08)) + _taper((1050, 1000), (1070, 1200), 120, 90, _shade(LENA['pants'], .08)) + R(1180, 700, 520, 26, '#96745a', 10) + R(1420, 726, 26, 400, '#765640') + mug(1290, 690, 1, 1, .9) + R(1440, 672, 170, 22, '#c96f65', 4)
    return doc(o, "happiness")


def s_beach():
    o = ocean(420) + '<path d="M-50,760 Q500,690 1000,750 T1970,720 V1130 H-50 Z" fill="#f0d9b8"/><path d="M-50,752 Q500,682 1000,742 T1970,712" stroke="#ffffff" stroke-width="16" fill="none" opacity=".8"/>' + ch(LENA, 700, 520, .46, "happy", look=.8, walk=True, t=1.18, pose=hands(-108, 292, 130, 250), held=lambda h, s: R(h[1][0] - 14, h[1][1] + 10, 34, 18, "#2a2420", 7) + R(h[1][0] + 4, h[1][1] + 24, 34, 18, "#2a2420", 7))
    o += "".join(E(240 + 66 * i, 916 - 4 * i + (12 if i % 2 else 0), 12, 6, "#d3b88f") for i in range(6))
    return doc(o, "happiness")


def wedding(cx=0) -> str:
    o = R(-50, -50, 2020, 1180, "#f0dfca") + R(-50, 800, 2020, 330, "#c9a27e") + E(960, 930, 900, 130, "#dcbc96")
    o += "".join(f'<path d="M{-40 + i * 400},40 q200,170 400,0" stroke="#765640" stroke-width="4" fill="none"/>' + "".join(E(-40 + i * 400 + 66 * j, 40 + 85 * (1 - ((j - 3) / 3) ** 2), 10, 10, "#ffd58a") + glow(-40 + i * 400 + 66 * j, 40 + 85 * (1 - ((j - 3) / 3) ** 2), 60, .6) for j in range(7)) for i in range(5))
    for x in (260, 1690):
        o += R(x - 120, 640, 240, 200, "#fffaf3", 12) + E(x, 640, 140, 26, "#ffffff") + "".join(E(x - 26 + 26 * i, 590 - 16 * (i % 2), 24, 24, c) for i, c in enumerate(("#c96f65", "#f2d9b0", "#8271b5"))) + R(x - 12, 600, 24, 36, "#83b5d2", 5)
    return o


def s_wedding():
    o = wedding() + ch(GUEST[1], 760, 440, .56, "laugh", look=.4, pose="wave_r") + ch(GUEST[0], 930, 440, .56, "happy", look=-.4, pose="open") + ch(AUNT, 1300, 372, .74, dict(brow_in=5, brow_out=4, eye=1, smile=.8, open=.2), walk=True, t=1.18, look=-.8, lean=-4, pose="open_l")
    o += ch(LENA, 420, 330, .86, "happy", look=.6, pose="phone_r", held=with_cup)
    return doc(o, "happiness")


def s_aw():
    o = cam(wedding(), 1.25, 1000, 480) + ch(LENA, 640, 540, 1.16, POLITE, look=.6, pose=hands(-108, 280, 40, 150), held=with_cup) + ch(AUNT, 1230, 550, 1.16, dict(brow_in=9, brow_out=-3, eye=.9, smile=-.2, open=.22), look=-.7, tilt=-17, pose=hands(-240, 120, 20, 70))
    return doc(o + f'<g transform="rotate(-6 1500 300)">{txt(1530, 300, "Aw.", 120, "#c96f65")}</g>', "happiness")


def s_after_aw():
    o = f'<g filter="url(#blur)">{cam(wedding(), 1.6, 700, 480)}</g>' + ch(LENA, 960, 640, 1.75, dict(brow_in=5, brow_out=0, eye=.95, smile=.32, open=0), look=-.35, gaze_y=.35, tilt=-3)
    return doc(o)


def sticker(x, y, k=1.0, r=-8) -> str:
    return f'<g filter="url(#sh)" transform="rotate({r} {x} {y})">{R(x - 72 * k, y - 38 * k, 144 * k, 76 * k, "#c96f65", 20 * k)}{txt(x, y + 18 * k, "aw", 56 * k, "#ffffff")}</g>'


def s_sticker():
    o = hall(True, 0, True) + ch(LENA, 640, 330, .80, dict(brow_in=4, brow_out=3, eye=.95, smile=.2, open=0), look=-.35, gaze_y=.8, tilt=-7, pose=hands(-108, 292, 6, 110)) + sticker(630, 400, .62)
    return doc(cam(o, 1.75, 700, 470))


def s_gallery_wide():
    o = gallery() + ch(GUEST[1], 300, 372, .66, "happy", look=.5) + ch(GUEST[2], 470, 380, .66, "calm", look=.5, pose="chin") + ch(JESS, 960, 350, .74, "laugh", pose="open", look=-.3) + ch(GUEST[0], 1190, 372, .68, "happy", look=-.6, pose="explain_l") + ch(CAST["nora"], 1360, 380, .66, "happy", look=-.6)
    o += drinks(1500, 850) + cam(back(LENA, 200, 470, 1.25), 1, 960, 540)
    return doc(o, "relationships")


def s_midnight():
    o = R(-50, -50, 2020, 1180, "#26344c") + city_window(1330, 120, 390, 380, 0, True) + R(260, 420, 1000, 420, "#4a4368", 50) + R(420, 470, 640, 200, "#cfc6e2", 80) + ch(LENA, 740, 640, 1.0, "smile", full=False, look=.25, gaze_y=.7, tilt=9, pose=hands(-60, 170, 34, 120), held=with_phone) + '<path d="M150,850 Q740,760 1370,850 V1130 H150 Z" fill="#5f6fa0"/><path d="M150,850 Q740,760 1370,850" stroke="#8ea0cc" stroke-width="18" fill="none"/>'
    o += glow(790, 690, 380, .55, "gb") + R(1410, 760, 300, 370, "#5c4231", 14) + txt(1560, 850, "12:04", 60, "#ffcf8a")
    inner = R(1276, 90, 544, 100, "#f1e5d3") + E(1340, 146, 24, 24, "#c96f65") + txt(1380, 160, "Jess", 38, INK, 900, "start") + blue_painting(1306, 214, 330, 230, False) + bubble(1306, 466, "Done?", size=42) + bubble(1560, 582, "Not yet.", True, 42)
    o += f'<g transform="rotate(3 1540 480)"><g filter="url(#sh)">{R(1250, 64, 590, 680, "#2a2f3a", 54)}</g><clipPath id="mdn">{R(1270, 84, 550, 640, "#fff", 40)}</clipPath><g clip-path="url(#mdn)">{R(1270, 84, 550, 640, "#fffaf3")}{inner}</g></g>'
    return doc(o)


def s_wave():
    o = cam(gallery(), 1.25, 960, 450) + ch(GUEST[1], 520, 480, .92, "happy", look=.6) + ch(JESS, 960, 430, .96, "happy", pose="wave", look=-.35, tilt=-4) + ch(GUEST[0], 1290, 470, .94, "happy", look=-.8, pose=hands(-250, 90, 108, 292)) + ch(GUEST[2], 1600, 490, .92, "calm", look=-.7)
    return doc(o + f'<g filter="url(#blur)">{back(GUEST[2], 160, 640, 1.3)}</g>', "relationships")


def gwindow() -> str:
    return gallery(False) + city_window(980, 150, 620, 470, 0, True)


def s_gap():
    o = gwindow() + ch(GUEST[1], 940, 372, .76, "happy", look=.6, pose="explain_r") + ch(GUEST[0], 1190, 360, .76, "laugh", look=-.2, pose="open") + ch(GUEST[2], 1430, 372, .76, "happy", look=-.6, pose="explain_l")
    o += ch(LENA, 560, 360, .78, POLITE, look=.65, lean=4, pose="phone_r", held=with_cup)
    return doc(o)


def s_beachphoto():
    pic = lambda h, s: f'<g transform="rotate(-5 {h[0][0]} {h[0][1]})">{R(h[0][0] - 70 * s, h[0][1] - 150 * s, 230 * s, 160 * s, "#2a2f3a", 14)}{R(h[0][0] - 60 * s, h[0][1] - 140 * s, 210 * s, 70 * s, "#9fc4de")}{R(h[0][0] - 60 * s, h[0][1] - 72 * s, 210 * s, 36 * s, "#4f8fb0")}{R(h[0][0] - 60 * s, h[0][1] - 38 * s, 210 * s, 38 * s, "#f0d9b8")}{E(h[0][0] + 100 * s, h[0][1] - 110 * s, 16 * s, 16 * s, "#fff1c4")}</g>'
    o = cam(gwindow(), 1.3, 1100, 480) + ch(GUEST[1], 940, 470, 1.0, "laugh", look=.7) + ch(GUEST[2], 1580, 470, 1.0, "laugh", look=-.7) + ch(GUEST[0], 1260, 450, 1.02, "happy", look=0, gaze_y=.6, pose=hands(-40, 190, 50, 190), held=pic)
    o += ch(LENA, 430, 480, 1.0, dict(brow_in=5, brow_out=2, eye=.95, smile=.45, open=0), look=.7, gaze_y=.2, pose="phone_r", held=with_cup)
    return doc(o)


def s_cup():
    o = f'<g filter="url(#blur)">{cam(gallery(False), 1.5, 900, 400)}</g>' + ch(LENA, 1400, 470, 1.6, SMALL, look=-.5, gaze_y=1, tilt=-8, pose=hands(-108, 290, 108, 290))
    o += f'<g filter="url(#sh)"><path d="M360,330 H880 L820,980 Q816,1010 780,1010 H460 Q424,1010 420,980 Z" fill="#fffaf3"/></g>' + E(620, 330, 260, 66, "#e9d7bf") + E(620, 344, 226, 50, "#d2bb9c") + E(620, 366, 120, 20, "#b99a72", .7) + f'<path d="M412,890 H828" stroke="#e9d7bf" stroke-width="8"/>'
    o += _taper((1060, 1300), (985, 960), 230, 180, LENA["shirt"]) + _taper((970, 930), (890, 720), 170, 190, LENA["skin"]) + "".join(R(560 - 6 * i, 560 + 92 * i, 330, 84, _shade(LENA["skin"], -.03 * i), 42) for i in range(4))
    return doc(o)


def s_ten_steps():
    o = gallery() + ch(GUEST[1], 800, 372, .60, "happy", look=.6) + ch(JESS, 990, 360, .64, "laugh", pose="open", look=.5) + ch(GUEST[0], 1190, 372, .62, "laugh", look=-.6)
    o += back(LENA, 430, 450, 1.35)
    return doc(o, "relationships")


def s_jess_story():
    o = cam(gallery(), 1.7, 960, 400) + ch(JESS, 960, 470, 1.25, "laugh", pose=hands(-230, 20, 200, 60), look=.55, tilt=5) + f'<g filter="url(#blur)">{back(GUEST[1], 330, 640, 1.45)}{back(GUEST[0], 1640, 640, 1.45)}</g>'
    return doc(o, "happiness")


def s_decide():
    o = cam(gallery(False), 1.45, 1300, 440) + R(1530, 140, 300, 1000, "#765640", 6) + R(1552, 160, 256, 1000, "#5f93b3") + E(1580, 620, 12, 12, "#e6b75a") + txt(1680, 118, "EXIT", 44, "#8ba987")
    o += ch(LENA, 820, 500, 1.35, SMALL, look=-.75, tilt=-4, lean=3, pose=hands(-190, 90, 108, 290))
    return doc(o)


def s_coat():
    o = gallery(left=False) + ch(GUEST[1], 860, 380, .60, "happy", look=.5) + ch(JESS, 1020, 368, .64, "laugh", look=.6, tilt=5, pose="open") + ch(GUEST[0], 1190, 380, .62, "laugh", look=-.5)
    o += R(330, 210, 300, 16, "#5c4231", 6) + "".join(f'<g transform="rotate({a} {x} 226)"><path d="M{x},226 v26 l-46,34 h92 l-46,-34" stroke="#5c4231" stroke-width="8" fill="none"/></g>' for x, a in ((390, 0), (480, 17), (570, 0)))
    coat = lambda h, s: f'<path d="M{h[1][0] - 70 * s},{h[1][1] - 26 * s} Q{h[1][0]},{h[1][1] - 60 * s} {h[1][0] + 74 * s},{h[1][1] - 22 * s} L{h[1][0] + 60 * s},{h[1][1] + 250 * s} Q{h[1][0]},{h[1][1] + 276 * s} {h[1][0] - 62 * s},{h[1][1] + 246 * s} Z" fill="#a8876a"/>'
    o += ch(LENA, 200, 340, .84, SMALL, look=-.8, gaze_y=.2, walk=True, t=1.18, lean=-3, pose=hands(-108, 285, 40, 170), held=coat)
    return doc(o)


def s_msg():
    inner = head_row("Jess", "#c96f65") + bubble(690, 250, "Hey. You left|without saying|anything.", size=44) + bubble(690, 470, "That kind of hurt.", size=44) + bubble(690, 590, "Can we talk|tonight?", size=44)
    o = R(-50, -50, 2020, 1180, "#c9a27e") + "".join(f'<path d="M-50,{y} q500,14 1000,0 t1020,0" stroke="#b18a66" stroke-width="5" fill="none" opacity=".5"/>' for y in range(90, 1080, 160)) + '<path d="M-50,-50 H700 L200,1130 H-50 Z" fill="#fff1c4" opacity=".22"/>' + mug(330, 560, 1, 1, 2.0)
    return doc(o + handset(inner, thumb=(760, 1010)))


def s_facedown():
    o = kitchen(False, .3) + ch(LENA, 760, 404, .80, SMALL, look=.75, gaze_y=.2, lean=-4, pose=hands(-196, 240, 108, 292))
    o += R(556, 632, 92, 12, "#2a2f3a", 6)
    return doc(cam(o, 1.35, 760, 500))


def s_clean1():
    o = kitchen(False, .3) + ch(LENA, 1090, 404, .80, SMALL, look=-.7, gaze_y=.25, lean=5, pose=hands(-100, 270, 200, 236), held=lambda h, s: R(h[1][0] - 50 * s, h[1][1] + 4 * s, 104 * s, 44 * s, "#e6b75a", 14)) + R(556, 632, 92, 12, "#2a2f3a", 6)
    return doc(cam(o, 1.2, 920, 500))


def s_delete():
    inner = head_row("Jess", "#c96f65") + bubble(690, 240, "Can we talk|tonight?", size=44) + R(680, 640, 470, 90, "#ffffff", 45) + txt(716, 700, "Of course!", 44, INK, 800, "start") + R(918, 660, 5, 50, "#8271b5") + E(1182, 684, 34, 34, "#8271b5") + "".join(R(676 + 54 * a, 770 + 74 * b, 46, 62, "#ffffff", 10) for a in range(10) for b in range(4))
    return doc(R(-50, -50, 2020, 1180, "#c9b093") + handset(inner, bg="#eee3d2", thumb=(1150, 960)))


def s_clean2():
    o = kitchen(True, .8) + ch(LENA, 1390, 408, .78, dict(brow_in=2, brow_out=-2, eye=.7, smile=-.1, open=0), look=-.3, gaze_y=.6, pose=hands(-200, 236, 100, 270), held=lambda h, s: R(h[0][0] - 50 * s, h[0][1] + 4 * s, 104 * s, 44 * s, "#e6b75a", 14)) + R(556, 632, 92, 12, "#2a2f3a", 6)
    o += "".join(f'<path d="M{x},{y - 22} L{x + 5},{y - 5} L{x + 22},{y} L{x + 5},{y + 5} L{x},{y + 22} L{x - 5},{y + 5} L{x - 22},{y} L{x - 5},{y - 5} Z" fill="#ffffff"/>' for x, y in ((420, 600), (820, 480), (1010, 720), (1620, 460), (1500, 760)))
    return doc(o)


def s_stuck():
    inner = head_row("Jess", "#c96f65") + txt(940, 330, "7:58", 110, INK) + bubble(690, 440, "Stuck at work.|Another day?", size=50)
    o = R(-50, -50, 2020, 1180, "#3d4a5c") + "".join(f'<path d="M-50,{y} q500,14 1000,0 t1020,0" stroke="#34404f" stroke-width="5" fill="none"/>' for y in range(90, 1080, 160)) + glow(940, 520, 900, .55, "gb")
    return doc(o + handset(inner, y=110, h=860, hand=False))


def s_shoulders2():
    return doc(kitchen_shoulders(lit=.5), None, "#cfd9e4", .35)


def half(svg, x, cid) -> str:
    return f'<clipPath id="{cid}">{R(x, 0, 960, 1080, "#fff")}</clipPath><g clip-path="url(#{cid})">{svg}</g>'


def s_split():
    a = cam(hall(True, 0, True) + ch(LENA, 500, 372, .70, SHUT, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292)), 1.4, 500, 500, dx=-480)
    b = cam(kitchen(True, .45) + ch(LENA, 500, 372, .70, SHUT, tilt=6, head_dy=10, pose=hands(-108, 292, 108, 292)) + R(620, 628, 74, 14, "#2a2f3a", 6), 1.4, 500, 500, dx=480)
    return doc(half(a, 0, "ha") + half(b + R(960, 0, 960, 1080, "#5d7f98", 0, .26), 960, "hb") + R(952, 0, 16, 1080, "#fffaf3"))


def s_notice():
    o = kitchen(True, .45) + ch(LENA, 620, 480, 1.1, dict(brow_in=6, brow_out=2, eye=1.05, smile=-.05, open=0), look=.5, gaze_y=.75, tilt=-4, pose=hands(-108, 290, 8, 90)) + R(960, 760, 0, 0, "#000")
    return doc(cam(o + R(900, 632, 92, 12, "#2a2f3a", 6), 1.15, 760, 500), None, "#cfd9e4", .35)


def s_years():
    o = R(-50, -50, 2020, 1180, "url(#st_wall)")
    for i, (e, n, c) in enumerate(((0, False, None), (.45, False, "#c96f65"), (.1, False, "#ffffff"), (1, False, "#8ba987"))):
        x = 90 + i * 450
        o += city_window(x, 150, 360, 400, e, n)
        if c:
            o += "".join(E(x + 20 + (j * 67) % 330, 170 + (j * 113) % 360, 9, 9, c, .9) for j in range(14))
        o += R(x + 120, 560, 0, 0, "#000") + ch(LENA, x + 180, 640, .62, (SOFT, "happy", SOFT, SHUT)[i], full=False, look=(-.4, .3, 0, 0)[i], tilt=(3, -4, 5, 5)[i], pose=(hands(-30, 126, 30, 126), "chin", hands(-30, 100, 30, 100), hands(-30, 126, 30, 126))[i], held=None if i == 1 else lambda h, s: mug((h[0][0] + h[1][0]) / 2, h[0][1] + 24 * s, 1, 1, .85 * s))
        o += R(x - 30, 830, 420, 26, P["wood"], 8)
    return doc(o + R(-50, 856, 2020, 300, P["wainscot"]), "happiness")


def s_married():
    o = living(1, True, True) + couch(960, 520, 1180) + crossed(1210, 520 + 302 * .74, .74, 0) + ch(GUEST[1], 1210, 520, .74, "sad", full=False, look=-.75, pose=hands(-108, 200, 40, 170)) + ch(GUEST[2], 700, 520, .74, "calm", full=False, look=-.5, gaze_y=.3, pose=hands(-96, 120, 96, 120))
    o += '<path d="M560,560 L700,582 L840,560 V772 L700,794 L560,772 Z" fill="#fffaf3"/><path d="M700,582 V794" stroke="#d9c9b4" stroke-width="5"/>' + "".join(R(580 + (a * 142), 606 + b * 28, 100, 9, "#8a7d70", 4) for a in range(2) for b in range(5)) + R(500, 806, 900, 80, "#7f9883", 26)
    return doc(cam(o, 1.12, 960, 560))


def s_campus():
    o = R(-50, -50, 2020, 1180, "url(#st_sky)") + R(-50, 640, 2020, 500, "#9cb98f") + R(240, 220, 1440, 430, "#c98f70") + '<path d="M760,220 L960,90 L1160,220 Z" fill="#b97d60"/>' + "".join(R(300 + i * 150, 290 + b * 170, 80, 110, "#fdeec9", 8) for i in range(9) if i not in (4,) for b in range(2)) + R(890, 420, 140, 230, "#765640", 60)
    for x, c in ((130, "#d9a441"), (1790, "#c96f65")):
        o += R(x - 16, 520, 32, 260, "#765640") + E(x, 430, 170, 170, c) + E(x - 60, 380, 90, 90, _shade(c, .12))
    o += '<path d="M700,1130 Q900,760 960,650 Q1040,780 1300,1130 Z" fill="#efe0c8"/>' + R(420, 790, 1080, 30, "#96745a", 8) + R(420, 690, 1080, 26, "#96745a", 8) + "".join(R(x, 700, 22, 260, "#5c4231") for x in (470, 1430))
    o += ch(CAST["nora"], 780, 520, .78, "laugh", sit=True, full=False, look=.7, tilt=5, pose="table") + ch(GUEST[0], 1080, 520, .78, "happy", sit=True, full=False, look=-.7, tilt=-5, pose="explain_l")
    return doc(o + "".join(f'<path d="M{(i * 251) % 1900},{(i * 167) % 700} q14,-12 26,2 q-12,14 -26,-2 Z" fill="{("#d9a441", "#c96f65")[i % 2]}"/>' for i in range(16) if not (680 < (i * 251) % 1900 < 1180 and (i * 167) % 700 > 330)), "relationships")


def s_studio():
    o = walls(floor=860) + city_window(120, 120, 380, 380, 0, True) + floor_lamp(620, 900, True) + "".join(R(1660 + 22 * i, 540 + 14 * i, 190, 330, c, 4) for i, c in enumerate(("#8ba987", "#e6b75a", "#c96f65")))
    o += '<path d="M1010,960 L1110,200 M1500,960 L1400,200" stroke="#96745a" stroke-width="22"/>' + R(960, 700, 590, 24, "#96745a", 6) + blue_painting(980, 250, 550, 430, False) + ch(JESS, 760, 380, .86, "hopeful", look=.7, pose=hands(-108, 292, 130, 10), held=lambda h, s: f'<g transform="rotate(4 {h[1][0]} {h[1][1]})">{R(h[1][0] - 24, h[1][1] - 74, 62, 116, "#2a2f3a", 12)}</g>')
    o += "".join(E(700 + dx, 520 + dy, r, r * .8, "#5b9bc4") for dx, dy, r in ((0, 0, 13), (44, 60, 9), (90, 20, 7)))
    return doc(o + bubble(1120, 80, "Done?", size=54), "relationships")


def floor_scene(e, k=1.0, cx=900, cy=640, tint="#cfd9e4", to=.28, x=860, y=560, extra="", warm=False, **kw) -> str:
    s = .72
    o = kitchen(True, .5) + crossed(x, y + 302 * s, s, 0) + ch(LENA, x, y, s, e, full=False, **kw) + extra
    return doc(cam(o, k, cx, cy), None, None if warm else tint, to)


def s_floor():
    return floor_scene(SMALL, 1.05, 900, 580, look=.2, gaze_y=.4, tilt=4, pose=hands(-120, 270, 120, 270), extra=E(640, 960, 120, 10, "#fff", .5) + E(1200, 990, 160, 12, "#fff", .4))


def thought(x, y, rx, ry, inner, cid) -> str:
    return f'<g filter="url(#sh)">{E(x, y, rx + 12, ry + 12, "#fffaf3")}</g><clipPath id="{cid}">{E(x, y, rx, ry, "#fff")}</clipPath><g clip-path="url(#{cid})">{inner}</g>'


def s_q_home():
    inner = cam(living(1, True, True) + couch(960, 540), .62, 960, 560, dx=440, dy=-200)
    return floor_scene(SOFT, 1.0, 960, 540, warm=True, x=560, look=.6, gaze_y=-.35, tilt=4, pose=hands(-120, 270, 40, 200), extra=thought(1400, 340, 440, 250, inner, "th1") + E(880, 470, 26, 26, "#fffaf3") + E(800, 520, 15, 15, "#fffaf3"))


def s_q_man():
    inner = R(900, 60, 1000, 600, "#7a4d40") + glow(1500, 160, 400, .7) + ch(MAN, 1400, 340, .95, dict(brow_in=6, brow_out=-1, eye=.95, smile=.2, open=0), full=False, look=-.5, tilt=-4)
    return floor_scene(dict(brow_in=7, brow_out=0, eye=.8, smile=.12, open=0), 1.0, 960, 540, warm=True, x=560, look=-.4, gaze_y=.5, tilt=-7, pose=hands(-120, 270, 60, -20), extra=thought(1400, 340, 440, 250, inner, "th2") + E(880, 470, 26, 26, "#fffaf3") + E(800, 520, 15, 15, "#fffaf3"))


def s_tonight():
    o = kitchen(True, .25) + crossed(985, 660 + 302 * .5, .5, 0) + ch(LENA, 985, 660, .5, SMALL, full=False, look=-.8, gaze_y=-.1, pose=hands(-60, 240, 60, 240))
    return doc(o, None, "#aebfd0", .55)


def s_jess_hurt():
    o = R(-50, -50, 2020, 1180, "#efe6da") + glow(960, 120, 800, .6) + f'<g filter="url(#blur)">{cam(blue_painting(500, 100, 920, 560), 1, 960, 540)}</g>' + ch(JESS, 960, 660, 1.75, HURT, look=-.3, gaze_y=.35, tilt=-4)
    return doc(o)


def s_hover():
    inner = head_row("Jess", "#c96f65") + bubble(690, 240, "Stuck at work.|Another day?", size=44) + E(940, 620, 92, 92, "#8ba987") + '<path d="M902,592 q-4,-16 14,-22 l16,30 l-12,14 q10,24 34,34 l14,-12 l28,18 q-6,18 -24,16 q-58,-14 -70,-78 Z" fill="#ffffff"/>' + txt(940, 770, "Call", 46)
    return doc(R(-50, -50, 2020, 1180, "#6f7d8c") + glow(940, 520, 900, .4, "gb") + handset(inner, thumb=(900, 830)))


def store(k=1.0) -> str:
    """Jess's work: a small stockroom, one lamp."""
    o = R(-50, -50, 2020, 1180, "#b7a48e") + R(-50, 850, 2020, 300, "#8a6d58") + "".join(R(60 + a * 480, 170 + b * 210, 420, 16, "#765640", 4) + "".join(R(80 + a * 480 + c * 128, 74 + b * 210, 104, 96, ("#d9b98c", "#c9a27e", "#e3c9a0")[(a + b + c) % 3], 6) + R(120 + a * 480 + c * 128, 74 + b * 210, 22, 96, "#b98f6a", 0, .6) for c in range(3)) for b in range(3) for a in range(4))
    return o + glow(960, 40, 800, .55)


def call_split(le, je, lk=None, jk=None, line=True) -> str:
    lk, jk = lk or {}, jk or {}
    a = kitchen(True, .5) + crossed(860, 560 + 302 * .72, .72, 0) + ch(LENA, 860, 560, .72, le, full=False, pose=lk.pop("pose", hands(-120, 270, 84, -62)), held=ear(0), **lk)
    b = store() + ch(JESS, 860, 540, .84, je, pose=jk.pop("pose", hands(-108, 292, 84, -62)), held=ear(0), **jk) + R(300, 840, 1200, 40, "#96745a", 8) + R(300, 880, 1200, 300, "#765640") + R(420, 770, 150, 72, "#d9b98c", 6)
    return half(cam(a, 1.35, 860, 610, dx=-480), 0, "ha") + half(cam(b, 1.25, 860, 560, dx=480), 960, "hb") + R(953, 0, 14, 1080, "#fffaf3")


def s_call():
    return doc(call_split(SMALL, dict(brow_in=1, brow_out=1, eye=.75, smile=-.2, open=0), dict(look=.3, tilt=5), dict(look=-.2, tilt=5, gaze_y=.2)))


def on_phone(e, k, cx, cy, to=.2, hand=(-120, 270), **kw) -> str:
    """Lena on the kitchen floor with the phone at her ear: same place as the split call, closer."""
    o = kitchen(True, .5) + crossed(860, 560 + 302 * .72, .72, 0) + ch(LENA, 860, 560, .72, e, full=False, pose=hands(*hand, 84, -62), held=ear(0), **kw)
    return doc(cam(o, k, cx, cy), None, "#dfe4ea", to)


def s_admit():
    return on_phone(dict(brow_in=8, brow_out=-1, eye=.85, smile=-.1, open=.25), 2.1, 900, 600, .3, (-40, 230), look=-.35, gaze_y=.55, tilt=6)


def s_speech():
    o = gallery() + ch(JESS, 960, 350, .76, dict(brow_in=6, brow_out=3, eye=1.05, smile=.35, open=.2), look=-.8, tilt=-3, pose=hands(-108, 292, 30, 90), held=lambda h, s: R(h[1][0] - 40, h[1][1] - 46, 78, 54, "#fffaf3", 4))
    for i, x in enumerate((150, 430, 1180, 1470, 1760)):
        o += back((GUEST * 2)[i], x, 700, 1.05)
    o += E(800, 960, 130, 24, "#fff4dc", .85) + glow(800, 940, 260, .8)
    return doc(o, "loneliness")


def s_mad():
    o = cam(store(), 1.4, 960, 450) + ch(JESS, 1000, 590, 1.45, dict(brow_in=-2, brow_out=0, eye=.8, smile=-.3, open=0), look=.35, gaze_y=.25, tilt=4, pose=hands(-20, 220, 84, -62), held=ear(0))
    return doc(o)


def s_explain():
    return on_phone(dict(brow_in=6, brow_out=2, eye=.95, smile=-.05, open=.3), 1.6, 860, 620, .3, (-220, 60), look=-.5, tilt=-4)


def s_fair():
    return on_phone(dict(brow_in=6, brow_out=-1, eye=.55, smile=.05, open=0), 2.6, 880, 560, look=-.1, gaze_y=.7, tilt=5)


def s_quiet():
    return doc(call_split(dict(brow_in=5, brow_out=0, eye=.6, smile=0, open=0), dict(brow_in=3, brow_out=0, eye=.6, smile=0, open=0), dict(look=.45, tilt=7, gaze_y=.5), dict(look=-.45, tilt=-6, gaze_y=.5)))


def s_blueone():
    return doc(call_split(dict(brow_in=7, brow_out=0, eye=.03, smile=-.1, open=0), dict(brow_in=3, brow_out=4, eye=.9, smile=.12, open=0), dict(look=.1, tilt=8, head_dy=8), dict(look=-.5, tilt=5)))


def s_doors():
    o = R(-50, -50, 2020, 1180, "url(#st_wall)") + R(-50, 880, 2020, 300, "url(#st_floor)")
    for i, (p, c) in enumerate(((GUEST[0], "#8ba987"), (CAST["nora"], "#e6b75a"), (GUEST[2], "#c96f65"))):
        x = 330 + i * 630
        o += R(x - 205, 90, 410, 794, P["wood"], 6) + R(x - 180, 116, 360, 768, c) + R(x - 140, 160, 280, 260, _shade(c, -.1), 8) + R(x - 140, 480, 280, 330, _shade(c, -.1), 8) + E(x + 146, 510, 13, 13, "#fdeec9") + glow(x, 260, 330, .45) + ch(p, x, 366, .70, SHUT, tilt=(6, -5, 4)[i], head_dy=8, pose=hands(-108, 292, 108, 292))
    return doc(o, "happiness")


def s_worthcall():
    o = R(-50, -50, 2020, 1180, "#c9a27e") + "".join(f'<path d="M-50,{y} q500,14 1000,0 t1020,0" stroke="#b18a66" stroke-width="5" fill="none" opacity=".5"/>' for y in range(90, 1080, 160)) + glow(960, 460, 760, .7)
    inner = R(660, 90, 560, 800, "#5d7f98") + E(940, 330, 110, 110, "#c96f65") + ch(JESS, 940, 360, .62, "calm", full=False, pose="down") * 0 + txt(940, 356, "J", 110, "#ffffff") + txt(940, 520, "Jess", 72, "#ffffff") + txt(940, 610, "2:04", 60, "#dce8ec") + E(940, 770, 60, 60, "#c0553f") + R(908, 760, 64, 20, "#ffffff", 10)
    return doc(o + handset(inner, y=70, h=840, hand=False) + mug(1530, 640, 1, 1, 1.7))


def s_sunday_wide():
    o = gallery(day=True) + ch(JESS, 1010, 350, .74, dict(brow_in=-1, brow_out=1, eye=.85, smile=-.1, open=0), look=-.35, pose=hands(46, 118, -46, 132)) + ch(LENA, 1600, 350, .74, SMALL, look=-.75, walk=True, t=1.18)
    return doc(o, "reflection")


def s_side():
    """Seen from the painting: both look past us at it; its blue light is on their faces."""
    o = gallery(False, day=True)
    o = f'<g filter="url(#blur)">{cam(o, 1.2, 960, 500)}</g>' + ch(LENA, 700, 510, 1.15, SMALL, look=.15, gaze_y=-.4, pose=hands(-108, 290, 108, 290)) + ch(JESS, 1230, 500, 1.15, dict(brow_in=-1, brow_out=1, eye=.85, smile=-.05, open=0), look=-.1, gaze_y=-.4, pose=hands(46, 118, -46, 132))
    return doc(o + glow(960, 1150, 900, .22, "gb"))


def s_corner():
    o = gallery(False, day=True, left=False) + R(-300, 52, 1500, 700, "#efe6da") + blue_painting(150, 120, 900, 560) + ch(JESS, 1290, 380, .92, dict(brow_in=2, brow_out=3, eye=.95, smile=.3, open=.2), look=-.75, pose=hands(-250, 150, 108, 292)) + ch(LENA, 1600, 392, .90, dict(brow_in=5, brow_out=3, eye=1, smile=.2, open=0), look=-.8, lean=-3)
    return doc(o, "reflection")


def s_lean():
    o = R(-50, -50, 2020, 1180, "#efe6da") + blue_painting(-700, -760, 2100, 1500) + f'<g transform="rotate(-7 1560 1100)">{back(LENA, 1560, 640, 1.35)}</g>' + back(JESS, 760, 700, 1.35)
    return doc(o, "reflection")


def s_dorm():
    o = walls(floor=860) + city_window(1180, 150, 440, 380, .0, True) + shelf(260, 330, 360) + picture(720, 170, 200, 150, "#8ba987") + glow(560, 560, 520, .7)
    o += ch(CAST["nora"], 860, 470, 1.0, dict(brow_in=3, brow_out=4, eye=.95, smile=.7, open=0), full=False, look=.35, gaze_y=.4, tilt=5, pose=hands(-70, 236, 60, 130), held=with_phone)
    o += R(330, 770, 1160, 34, P["wood_top"], 10) + R(370, 804, 1080, 300, P["wood"]) + R(460, 560, 12, 208, P["wood_dark"]) + '<path d="M420,570 l40,-70 h60 l40,70 Z" fill="#ffe2a0"/>' + R(1120, 744, 220, 26, "#c96f65", 4) + R(1134, 720, 190, 24, "#4f86a8", 4) + mug(640, 768, 1, 1, .9)
    return doc(o, "happiness")


def s_empty_spot():
    """From the front of the room, over Jess's shoulder: everybody she knows, and one empty place."""
    o = gwindow() + E(1130, 930, 170, 34, "#fff4dc", .9) + glow(1130, 900, 330, .8)
    for i, x in enumerate((760, 930, 1330, 1510, 1700)):
        o += ch((GUEST * 2)[i], x, 380, .68, ("happy", "calm", "smile", "happy", "calm")[i], look=-.5)
    return doc(o + back(JESS, 360, 480, 1.35), "loneliness")


def pill(x, y, s) -> str:
    w = len(s) * 28 + 90
    return R(x - w / 2, y - 44, w, 88, INK, 44) + txt(x, y + 17, s, 48, "#fffaf3")


def s_two():
    a = cam(living(1, True, True) + couch(960, 540), .95, 1230, 560, dx=-480)
    b = R(960, -50, 1000, 1180, "#3d4a5c") + glow(1440, 560, 620, .5, "gb") + f'<g transform="rotate(7 1440 580)"><g filter="url(#sh)">{R(1270, 270, 340, 600, "#2a2f3a", 44)}</g>{R(1286, 286, 308, 568, "#fffaf3", 32)}{E(1440, 470, 64, 64, "#8ba987")}{bubble(1308, 590, "Can we|talk?", size=52)}</g>'
    return doc(half(a, 0, "ha") + half(b, 960, "hb") + R(952, 0, 16, 1080, "#fffaf3") + pill(480, 110, "GET BACK TO?") + pill(1440, 110, "GET AWAY FROM?"))


def s_ask():
    return doc(sit_couch("smile", k=1.75, cx=990, cy=610, look=0, tilt=4, pose=hands(-30, 126, 30, 126), held=lambda h, s: mug((h[0][0] + h[1][0]) / 2, h[0][1] + 24 * s, 1, 1, .9 * s)), "happiness")


def s_nodate():
    o = cam(R(-50, -50, 2020, 1180, "url(#st_sky)") + "".join(R(-60 + i * 330, 170 + 40 * (i % 3), 320, 640, c) + "".join(R(-20 + i * 330 + a * 92, 230 + 40 * (i % 3) + b * 130, 58, 78, "#fdf3dd", 6) for a in range(3) for b in range(4)) for i, c in enumerate(("#d9b98c", "#c98f70", "#a9b7a4", "#e3c9a0", "#b9a0a8", "#d9b98c"))) + R(-50, 800, 2020, 400, "#c9b7a2"), 1.05)
    o += ch(LENA, 720, 350, .86, dict(brow_in=6, brow_out=1, eye=.9, smile=.4, open=.2), look=.6, tilt=4, pose=hands(-108, 292, 66, 60)) + ch(MAN, 1200, 350, .86, dict(brow_in=5, brow_out=1, eye=.9, smile=.35, open=0), look=-.6, tilt=-3)
    return doc(o, "relationships")


def s_stomach():
    o = kitchen(False, .3) + ch(LENA, 700, 480, 1.08, SMALL, look=.45, gaze_y=.8, tilt=-3, pose=hands(-14, 210, 60, 130), held=with_phone)
    o = cam(o, 1.12, 800, 500) + f'<g filter="url(#sh)">{R(1180, 300, 600, 170, "#fffaf3", 40)}</g>' + E(1262, 385, 40, 40, "#8ba987") + txt(1326, 402, "Can we talk?", 60, INK, 900, "start")
    return doc(o)


def s_home_door():
    return shoulders(SHUT, 1.55, True, True, False)


def s_home_wide():
    return doc(sit_couch(SOFT, look=-.2, tilt=5, pose=hands(-30, 126, 30, 126), held=lambda h, s: mug((h[0][0] + h[1][0]) / 2, h[0][1] + 24 * s, 1, 1, .9 * s)), "happiness")


def s_end():
    o = hall(True, 0, True) + ch(LENA, 940, 340, .78, SOFT, look=-.4, tilt=4, pose=hands(-108, 292, 60, 90))
    return doc(cam(o, 1.0, 960, 540) + R(1130, 120, 660, 371, "#342b27", 22, .22) + txt(1460, 322, "end screen", 46, "#fffaf3", 800), "happiness")


# (section, start, end, framing, drawing)
SHOTS = [
    (0.0, 2.9, "medium two-shot", s_date), (2.9, 7.5, "wide", s_bye), (7.5, 10.2, "wide", s_enter), (10.2, 15.0, "medium - FRAME A", s_shoulders1), (15.0, 20.4, "close, mirror", s_mirror), (20.4, 26.1, "insert", s_dooralone),
    (26.1, 29.8, "medium", s_couch), (29.8, 36.5, "medium - FRAME B", s_tease), (36.5, 42.2, "wide", s_morning), (42.2, 48.3, "insert", s_calendar), (48.3, 50.0, "top-down", s_bed), (50.0, 53.0, "medium", s_cereal),
    (53.0, 59.4, "medium", s_train), (59.4, 62.2, "wide", s_beach), (62.2, 69.6, "wide", s_wedding), (69.6, 73.0, "medium two-shot", s_aw), (73.0, 76.4, "close", s_after_aw), (76.4, 86.2, "medium", s_sticker),
    (86.2, 93.6, "wide, over shoulder", s_gallery_wide), (93.6, 101.6, "medium + phone", s_midnight), (101.6, 110.5, "medium", s_wave), (110.5, 117.0, "wide", s_gap), (117.0, 125.0, "medium", s_beachphoto), (125.0, 128.9, "close insert", s_cup),
    (128.9, 134.0, "over shoulder", s_ten_steps), (134.0, 136.8, "medium, her view", s_jess_story), (136.8, 146.9, "close", s_decide), (146.9, 148.3, "wide", s_coat), (148.3, 156.6, "phone", s_msg), (156.6, 158.5, "medium", s_facedown),
    (158.5, 160.0, "medium", s_clean1), (160.0, 163.0, "phone", s_delete), (163.0, 165.3, "wide", s_clean2), (165.3, 170.0, "insert", s_stuck), (170.0, 174.1, "medium - FRAME B", s_shoulders2), (174.1, 181.0, "split A | B", s_split),
    (181.0, 185.4, "medium", s_notice), (185.4, 191.6, "four windows", s_years), (191.6, 198.6, "wide", s_married), (198.6, 203.0, "wide", s_campus), (203.0, 211.4, "medium", s_dorm), (211.4, 218.9, "wide", s_studio), (218.9, 228.7, "medium", s_floor),
    (228.7, 237.0, "medium + thought", s_q_home), (237.0, 248.6, "medium + thought", s_q_man), (248.6, 257.5, "very wide", s_tonight), (257.5, 262.5, "close", s_jess_hurt), (262.5, 271.0, "phone", s_hover), (271.0, 279.4, "split call", s_call),
    (279.4, 286.4, "close", s_admit), (286.4, 289.8, "wide, memory", s_speech), (289.8, 292.6, "close", s_mad), (292.6, 297.7, "medium", s_explain), (297.7, 301.2, "over shoulder, memory", s_empty_spot), (301.2, 305.4, "close", s_fair), (305.4, 308.2, "split call", s_quiet),
    (308.2, 317.1, "split call", s_blueone), (317.1, 320.3, "three doors", s_doors), (320.3, 328.4, "split", s_two), (328.4, 338.8, "insert", s_worthcall), (338.8, 346.7, "wide", s_sunday_wide), (346.7, 354.4, "medium, from painting", s_side), (354.4, 361.2, "medium", s_corner),
    (361.2, 364.0, "close, from behind", s_lean), (364.0, 369.3, "wide", s_nodate), (369.3, 378.3, "medium", s_stomach), (378.3, 383.8, "medium - FRAME A", s_home_door), (383.8, 392.4, "wide", s_home_wide), (392.4, 398.4, "close", s_ask), (398.4, 404.5, "wide + end screen", s_end),
]


def board(prefix, lo=1, hi=99, cols=3, cw=640, per=12) -> list[Path]:
    """Contact sheets of real frames (one still per shot), numbered and timed."""
    import tempfile

    from PIL import Image, ImageDraw, ImageFont

    from modules.illustration_kit import render_svg
    sel = [(i, *s) for i, s in enumerate(SHOTS, 1) if lo <= i <= hi]
    hh, bar, out = cw * 9 // 16, 50, []
    font = ImageFont.truetype(str(ROOT / "assets/fonts/Nunito-900.ttf"), 26)
    with tempfile.TemporaryDirectory() as td:
        with ThreadPoolExecutor(4) as ex:
            files = list(ex.map(lambda q: render_svg(q[4](), Path(td) / f"{q[0]}.png", W, H), sel))
        for n in range(0, len(sel), per):
            part = list(zip(sel, files))[n:n + per]
            sheet = Image.new("RGB", (cols * (cw + 14) + 14, -(-len(part) // cols) * (hh + bar + 14) + 14), "#f5ebdd")
            d = ImageDraw.Draw(sheet)
            for k, (q, f) in enumerate(part):
                x, y = 14 + (k % cols) * (cw + 14), 14 + (k // cols) * (hh + bar + 14)
                sheet.paste(Image.open(f).convert("RGB").resize((cw, hh), Image.LANCZOS), (x, y + bar))
                d.text((x + 4, y + 8), f"{q[0]}  {int(q[1] // 60)}:{q[1] % 60:04.1f}  {q[3]}", font=font, fill=INK)
            p = Path(f"{prefix}_{n // per + 1}.png")
            p.parent.mkdir(parents=True, exist_ok=True)
            sheet.save(p)
            out.append(p)
    return out


if __name__ == "__main__":
    print(board(sys.argv[2], *map(int, sys.argv[3:5])))
